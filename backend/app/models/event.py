from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Integer, Numeric, String

from app.extensions import db


class EventCategory(StrEnum):
    """Supported event categories."""

    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"


class Event(db.Model):
    """Bookable event record."""

    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("seats_available >= 0", name="ck_events_seats_non_negative"),
        CheckConstraint("ticket_price >= 0", name="ck_events_price_non_negative"),
    )

    id = db.Column(Integer, primary_key=True)
    code = db.Column(String(64), unique=True, nullable=False)
    name = db.Column(String(200), nullable=False)
    venue = db.Column(String(200), nullable=False, index=True)
    category = db.Column(String(32), nullable=False, index=True)
    starts_at = db.Column(DateTime(timezone=True), nullable=False, index=True)
    ticket_price = db.Column(Numeric(10, 2), nullable=False)
    seats_available = db.Column(Integer, nullable=False)
    created_at = db.Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    updated_at = db.Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    def to_dict(self) -> dict[str, Any]:
        """Serialize event fields for API responses."""
        price = Decimal(self.ticket_price)
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "venue": self.venue,
            "category": self.category,
            "starts_at": self.starts_at.isoformat(),
            "ticket_price": f"{price:.2f}",
            "seats_available": self.seats_available,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
