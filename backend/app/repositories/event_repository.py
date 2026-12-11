from datetime import UTC, datetime, time, timedelta
from typing import Any

from sqlalchemy import ColumnElement, func, select

from app.extensions import db
from app.models.event import Event

SORT_MAPPING: dict[str, Any] = {
    "date_asc": Event.starts_at.asc(),
    "date_desc": Event.starts_at.desc(),
    "price_asc": Event.ticket_price.asc(),
    "price_desc": Event.ticket_price.desc(),
}


class EventRepository:
    """Database access operations for Event records."""

    def get_by_id(self, event_id: int) -> Event | None:
        """Fetch an event by primary key."""
        return db.session.get(Event, event_id)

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
        base_filter = Event.starts_at > now
        total = db.session.scalar(
            select(func.count()).select_from(Event).where(base_filter)
        )
        stmt = (
            select(Event)
            .where(base_filter)
            .order_by(Event.starts_at.asc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        items = list(db.session.scalars(stmt).all())
        return items, int(total or 0)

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
        conditions = self._build_search_conditions(now, filters)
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

    def _build_search_conditions(
        self, now: datetime, filters: dict[str, Any]
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = [Event.starts_at > now]
        if filters.get("name"):
            conditions.append(Event.name.ilike(f"%{filters['name'].strip()}%"))
        if filters.get("venue"):
            conditions.append(Event.venue.ilike(f"%{filters['venue'].strip()}%"))
        if filters.get("category"):
            conditions.append(Event.category == filters["category"])
        if filters.get("date_from"):
            start_dt = datetime.combine(filters["date_from"], time.min, tzinfo=UTC)
            conditions.append(Event.starts_at >= start_dt)
        if filters.get("date_to"):
            end_dt = datetime.combine(
                filters["date_to"] + timedelta(days=1), time.min, tzinfo=UTC
            )
            conditions.append(Event.starts_at < end_dt)
        if filters.get("min_price") is not None:
            conditions.append(Event.ticket_price >= filters["min_price"])
        if filters.get("max_price") is not None:
            conditions.append(Event.ticket_price <= filters["max_price"])
        return conditions
