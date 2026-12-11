import math
from typing import Any

from app.clock import Clock, utc_now
from app.errors import DuplicateEventCodeError, EventNotFoundError
from app.models.event import Event
from app.repositories.event_repository import EventRepository

DEFAULT_PAGE = 1
DEFAULT_PER_PAGE = 12
MAX_PER_PAGE = 50


class EventService:
    """Event management business rules."""

    def __init__(
        self,
        event_repository: EventRepository,
        clock: Clock = utc_now,
    ) -> None:
        self._events = event_repository
        self._clock = clock

    def create_event(self, payload: dict[str, Any]) -> Event:
        """Create a new event while enforcing a unique event code."""
        if self._events.get_by_code(payload["code"]) is not None:
            raise DuplicateEventCodeError("An event with this code already exists.")

        event = Event(
            code=payload["code"],
            name=payload["name"],
            venue=payload["venue"],
            category=payload["category"],
            starts_at=payload["starts_at"],
            ticket_price=payload["ticket_price"],
            seats_available=payload["seats_available"],
        )
        return self._events.create(event)

    def list_upcoming(
        self, page: int = DEFAULT_PAGE, per_page: int = DEFAULT_PER_PAGE
    ) -> dict[str, Any]:
        """List upcoming events sorted by start time with pagination metadata."""
        safe_page = max(1, page)
        safe_per_page = max(1, min(per_page, MAX_PER_PAGE))
        items, total = self._events.list_upcoming(
            now=self._clock(), page=safe_page, per_page=safe_per_page
        )
        pages = math.ceil(total / safe_per_page) if total > 0 else 0
        return {
            "items": [event.to_dict() for event in items],
            "page": safe_page,
            "per_page": safe_per_page,
            "total": total,
            "pages": pages,
        }

    def get_event(self, event_id: int) -> Event:
        """Fetch a single event by ID or raise EventNotFoundError."""
        event = self._events.get_by_id(event_id)
        if event is None:
            raise EventNotFoundError("Event not found.")
        return event

    def update_event(self, event_id: int, payload: dict[str, Any]) -> Event:
        """Update an event while ensuring its code does not collide with another."""
        event = self.get_event(event_id)
        existing = self._events.get_by_code(payload["code"])
        if existing is not None and existing.id != event.id:
            raise DuplicateEventCodeError("An event with this code already exists.")

        event.code = payload["code"]
        event.name = payload["name"]
        event.venue = payload["venue"]
        event.category = payload["category"]
        event.starts_at = payload["starts_at"]
        event.ticket_price = payload["ticket_price"]
        event.seats_available = payload["seats_available"]
        return self._events.update(event)

    def delete_event(self, event_id: int) -> None:
        """Delete an event by ID."""
        event = self.get_event(event_id)
        self._events.delete(event)

    def search_events(self, filters: dict[str, Any]) -> dict[str, Any]:
        """Search upcoming events using optional filters and pagination."""
        page = filters.get("page", DEFAULT_PAGE)
        per_page = filters.get("per_page", DEFAULT_PER_PAGE)
        items, total = self._events.search_upcoming(now=self._clock(), filters=filters)
        pages = math.ceil(total / per_page) if total > 0 else 0
        return {
            "items": [event.to_dict() for event in items],
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
        }
