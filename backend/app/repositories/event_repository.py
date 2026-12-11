from datetime import datetime

from sqlalchemy import func, select

from app.extensions import db
from app.models.event import Event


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
