from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Drug(Base):
    __tablename__ = "drugs"

    aic: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    active_principle: Mapped[str | None] = mapped_column(String(512))
    presentation: Mapped[str | None] = mapped_column(String(1024))
    events: Mapped[list["ShortageEvent"]] = relationship(back_populates="drug")


class ShortageEvent(Base):
    __tablename__ = "shortage_events"
    __table_args__ = (
        CheckConstraint("status IN ('Active', 'Resolved')", name="valid_shortage_status"),
        Index("ix_shortage_events_status_drug_aic", "status", "drug_aic"),
        # SQLite supports partial indexes; this protects the one-current-event invariant.
        Index("uq_active_event_per_drug", "drug_aic", unique=True, sqlite_where=text("status = 'Active'")),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    drug_aic: Mapped[str] = mapped_column(ForeignKey("drugs.aic"), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    expected_end_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="Active")
    reason: Mapped[str | None] = mapped_column(Text)
    last_seen_in_sync: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    drug: Mapped[Drug] = relationship(back_populates="events")
