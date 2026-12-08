from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Drug, ShortageEvent
from .parser import ShortageRow, parse_workbook
from .scraper import download_latest_shortages


def apply_snapshot(session: Session, rows: list[ShortageRow], synced_at: datetime | None = None) -> dict[str, int]:
    """Apply a complete current AIFA snapshot, retaining prior event lifecycles."""
    synced_at = synced_at or datetime.now(timezone.utc).replace(tzinfo=None)
    incoming = {row.aic: row for row in rows}
    active_events = {event.drug_aic: event for event in session.scalars(select(ShortageEvent).where(ShortageEvent.status == "Active"))}
    created = 0
    refreshed = 0

    for aic, row in incoming.items():
        drug = session.get(Drug, aic)
        if drug is None:
            drug = Drug(aic=aic, name=row.name, active_principle=row.active_principle, presentation=row.presentation)
            session.add(drug)
        else:
            drug.name, drug.active_principle, drug.presentation = row.name, row.active_principle, row.presentation

        event = active_events.get(aic)
        if event is None:
            session.add(ShortageEvent(drug_aic=aic, start_date=row.start_date,
                                     expected_end_date=row.expected_end_date, reason=row.reason,
                                     status="Active", last_seen_in_sync=synced_at, created_at=synced_at))
            created += 1
        else:
            event.start_date = row.start_date
            event.expected_end_date = row.expected_end_date
            event.reason = row.reason
            event.last_seen_in_sync = synced_at
            refreshed += 1

    resolved = 0
    for aic, event in active_events.items():
        if aic not in incoming:
            event.status = "Resolved"
            event.resolved_at = synced_at
            resolved += 1

    session.commit()
    return {"rows_processed": len(rows), "created": created, "refreshed": refreshed, "resolved": resolved}


def run_sync(session: Session) -> dict[str, int]:
    with tempfile.TemporaryDirectory(prefix="aifa-shortages-") as directory:
        workbook = download_latest_shortages(Path(directory))
        rows = parse_workbook(workbook)
    return apply_snapshot(session, rows)
