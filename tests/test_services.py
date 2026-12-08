from datetime import date, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app.models import ShortageEvent
from app.parser import ShortageRow
from app.services import apply_snapshot


def row(aic: str, principle: str = "Principio"):
    return ShortageRow(aic=aic, name=f"Farmaco {aic}", active_principle=principle, presentation="10 mg compresse",
                       start_date=date(2025, 1, 1), expected_end_date=None, reason="Produzione")


def test_snapshot_creates_resolves_and_reopens_history():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        assert apply_snapshot(session, [row("001")], datetime(2025, 1, 2)) == {"rows_processed": 1, "created": 1, "refreshed": 0, "resolved": 0}
        assert apply_snapshot(session, [], datetime(2025, 2, 2))["resolved"] == 1
        assert apply_snapshot(session, [row("001")], datetime(2025, 3, 2))["created"] == 1
        events = session.query(ShortageEvent).order_by(ShortageEvent.id).all()
        assert [event.status for event in events] == ["Resolved", "Active"]
