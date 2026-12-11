from typing import Any

from app.clock import Clock, utc_now
from app.errors import DuplicateEventCodeError
from app.models.event import Event
from app.repositories.event_repository import EventRepository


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
