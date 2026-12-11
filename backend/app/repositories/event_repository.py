from datetime import datetime
from typing import Any

from sqlalchemy import func, select

from app.extensions import db
from app.models.booking import Booking, BookingStatus
from app.models.event import Event
from app.repositories.event_query_builder import (
    SORT_MAPPING,
    build_event_search_conditions,
)


class EventRepository:
    """Database access operations for Event records."""

    def get_by_id(self, event_id: int) -> Event | None:
        """Fetch an event by primary key."""
        return db.session.get(Event, event_id)

    def get_by_id_for_update(self, event_id: int) -> Event | None:
        """Fetch an event row with a PostgreSQL SELECT ... FOR UPDATE lock."""
        stmt = select(Event).where(Event.id == event_id).with_for_update()
        return db.session.scalar(stmt)

    def has_confirmed_bookings(self, event_id: int) -> bool:
        """Return True if the event has any confirmed bookings."""
        stmt = (
            select(Booking.id)
            .where(
                Booking.event_id == event_id,
                Booking.status == BookingStatus.CONFIRMED.value,
            )
            .limit(1)
        )
        return db.session.scalar(stmt) is not None

    def get_by_code(self, code: str) -> Event | None:
        """Fetch an event by its unique event code."""
        stmt = select(Event).where(Event.code == code)
        return db.session.scalar(stmt)

    def create(self, event: Event) -> Event:
        """Persist a new event record."""
        db.session.add(event)
        db.session.commit()
        return event

    def list_upcoming(
        self, now: datetime, page: int, per_page: int
    ) -> tuple[list[Event], int]:
        """Return paginated upcoming events sorted by start date ascending."""
        return self.search_upcoming(
            now=now, filters={"page": page, "per_page": per_page}
        )

    def update(self, event: Event) -> Event:
        """Commit changes to an existing event record."""
        db.session.commit()
        return event

    def delete(self, event: Event) -> None:
        """Delete an event record from the database."""
        db.session.delete(event)
        db.session.commit()

    def search_upcoming(
        self, now: datetime, filters: dict[str, Any]
    ) -> tuple[list[Event], int]:
        """Search upcoming events with optional filters, sorting, and pagination."""
        conditions = build_event_search_conditions(now, filters)
        page = filters.get("page", 1)
        per_page = filters.get("per_page", 12)
        order_clause = SORT_MAPPING.get(
            filters.get("sort", "date_asc"), Event.starts_at.asc()
        )
        total = db.session.scalar(
            select(func.count()).select_from(Event).where(*conditions)
        )
        stmt = (
            select(Event)
            .where(*conditions)
            .order_by(order_clause)
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        return list(db.session.scalars(stmt).all()), int(total or 0)
