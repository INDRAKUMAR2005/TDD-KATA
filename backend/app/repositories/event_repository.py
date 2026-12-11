from sqlalchemy import select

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
