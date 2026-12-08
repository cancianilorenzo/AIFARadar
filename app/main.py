from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date, datetime
import logging

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from .database import get_session, initialize_database
from .models import Drug, ShortageEvent
from .scraper import AIFADownloadError
from .services import run_sync

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="AIFA Drug Shortage API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok"}


class DrugOut(BaseModel):
    aic: str
    name: str
    active_principle: str | None
    presentation: str | None
    model_config = ConfigDict(from_attributes=True)


class EventOut(BaseModel):
    id: int
    start_date: date | None
    expected_end_date: date | None
    status: str
    reason: str | None
    last_seen_in_sync: datetime
    resolved_at: datetime | None
    model_config = ConfigDict(from_attributes=True)


class ActiveShortageOut(EventOut):
    drug: DrugOut


def canonical_aic(value: str) -> str:
    """Accept AIC codes copied from spreadsheets that omit the leading zero."""
    value = value.strip()
    return value.zfill(9) if value.isdigit() and len(value) < 9 else value


@app.get("/api/v1/shortages/active")
def active_shortages(
    search: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    session: Session = Depends(get_session),
):
    statement = (select(ShortageEvent).join(ShortageEvent.drug).options(joinedload(ShortageEvent.drug))
                 .where(ShortageEvent.status == "Active"))
    count_statement = select(func.count(ShortageEvent.id)).where(ShortageEvent.status == "Active")
    if search:
        condition = or_(Drug.name.ilike(f"%{search.strip()}%"), Drug.active_principle.ilike(f"%{search.strip()}%"))
        statement = statement.where(condition)
        count_statement = count_statement.join(ShortageEvent.drug).where(condition)
    total = session.scalar(count_statement) or 0
    items = session.scalars(statement.order_by(Drug.name).offset((page - 1) * page_size).limit(page_size)).unique().all()
    return {"items": [ActiveShortageOut.model_validate(item).model_dump() for item in items], "page": page, "page_size": page_size, "total": total}


@app.get("/api/v1/shortages/history/{aic}")
def shortage_history(aic: str, session: Session = Depends(get_session)):
    drug = session.get(Drug, canonical_aic(aic))
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    events = session.scalars(select(ShortageEvent).where(ShortageEvent.drug_aic == drug.aic).order_by(ShortageEvent.created_at)).all()
    return {"drug": DrugOut.model_validate(drug).model_dump(), "events": [EventOut.model_validate(event).model_dump() for event in events]}


@app.get("/api/v1/analytics/overview")
def analytics_overview(session: Session = Depends(get_session)):
    active_count = session.scalar(select(func.count()).select_from(ShortageEvent).where(ShortageEvent.status == "Active")) or 0
    average_duration = session.scalar(select(func.avg(func.julianday(ShortageEvent.resolved_at) - func.julianday(ShortageEvent.start_date))).where(ShortageEvent.status == "Resolved", ShortageEvent.start_date.is_not(None), ShortageEvent.resolved_at.is_not(None)))
    principles = session.execute(
        select(Drug.active_principle, func.count(ShortageEvent.id).label("count"))
        .join(ShortageEvent.drug)
        .where(ShortageEvent.status == "Active", Drug.active_principle.is_not(None), Drug.active_principle != "")
        .group_by(Drug.active_principle).order_by(func.count(ShortageEvent.id).desc()).limit(10)
    ).all()
    historical_count = session.scalar(select(func.count()).select_from(ShortageEvent)) or 0
    return {"total_active": active_count, "total_historical_events": historical_count,
            "average_resolved_duration_days": round(float(average_duration), 2) if average_duration is not None else None,
            "most_affected_principles": [{"active_principle": name, "count": count} for name, count in principles]}


@app.post("/api/v1/system/sync")
def sync(session: Session = Depends(get_session)):
    try:
        return run_sync(session)
    except AIFADownloadError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception:
        logging.exception("AIFA synchronization failed")
        raise HTTPException(status_code=502, detail="AIFA data could not be parsed or synchronized")
