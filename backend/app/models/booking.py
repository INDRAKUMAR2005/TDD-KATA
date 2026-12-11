from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String

from app.extensions import db


class BookingStatus(StrEnum):
    """Lifecycle states of a ticket booking."""

    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Booking(db.Model):
    """Ticket booking record with snapshotted price at booking time."""

    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="ck_bookings_tickets_positive"),
    )

    id = db.Column(Integer, primary_key=True)
    user_id = db.Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    event_id = db.Column(Integer, ForeignKey("events.id"), nullable=False)
    tickets = db.Column(Integer, nullable=False)
    total_price = db.Column(Numeric(10, 2), nullable=False)
    booked_at = db.Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )
    status = db.Column(
        String(20), nullable=False, default=BookingStatus.CONFIRMED.value
    )
    cancelled_at = db.Column(DateTime(timezone=True), nullable=True)

    event = db.relationship("Event", lazy="joined")

    def to_dict(self) -> dict[str, Any]:
        """Serialize booking details for API responses."""
        price = Decimal(self.total_price)
        data: dict[str, Any] = {
            "id": self.id,
            "user_id": self.user_id,
            "event_id": self.event_id,
            "tickets": self.tickets,
            "total_price": f"{price:.2f}",
            "booked_at": self.booked_at.isoformat(),
            "status": self.status,
            "cancelled_at": (
                self.cancelled_at.isoformat() if self.cancelled_at else None
            ),
        }
        if self.event is not None:
            data["event"] = self.event.to_dict()
        return data
