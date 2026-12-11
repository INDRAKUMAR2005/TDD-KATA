from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.errors import (
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
)
from app.models.booking import Booking
from app.models.event import Event, EventCategory
from app.services.booking_service import BookingService
from app.services.event_service import EventService


class FakeEventRepo:
    def __init__(self, event: Event | None = None) -> None:
        self.event = event

    def get_by_id(self, event_id: int) -> Event | None:
        return self.event if self.event and self.event.id == event_id else None

    def get_by_id_for_update(self, event_id: int) -> Event | None:
        return self.get_by_id(event_id)

    def get_by_code(self, code: str) -> Event | None:
        return self.event if self.event and self.event.code == code else None

    def update(self, event: Event) -> Event:
        return event


class FakeBookingRepo:
    def __init__(self, booking: Booking | None = None) -> None:
        self.booking = booking

    def create(self, booking: Booking) -> Booking:
        booking.id = 1
        return booking

    def get_by_id(self, booking_id: int) -> Booking | None:
        return self.booking if self.booking and self.booking.id == booking_id else None

    def list_by_user(self, user_id: int) -> list[Booking]:
        if self.booking and self.booking.user_id == user_id:
            return [self.booking]
        return []

    def commit(self) -> None:
        return None


def test_event_service_raises_not_found_for_missing_event() -> None:
    service = EventService(FakeEventRepo(None))  # type: ignore[arg-type]

    with pytest.raises(EventNotFoundError):
        service.get_event(999)

    with pytest.raises(EventNotFoundError):
        service.add_seats(999, 10)


def test_booking_service_rejects_exact_start_time_via_injected_clock() -> None:
    fixed_now = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
    event = Event(
        id=1,
        code="UNIT-1",
        name="Unit Concert",
        venue="Hall",
        category=EventCategory.CONCERT.value,
        starts_at=fixed_now,
        ticket_price=Decimal("20.00"),
        seats_available=10,
    )
    service = BookingService(
        FakeEventRepo(event),  # type: ignore[arg-type]
        FakeBookingRepo(),  # type: ignore[arg-type]
        clock=lambda: fixed_now,
    )

    with pytest.raises(EventAlreadyStartedError):
        service.book_tickets(user_id=1, event_id=1, tickets=1)


def test_booking_service_cancel_missing_booking_raises() -> None:
    fixed_now = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
    service = BookingService(
        FakeEventRepo(),  # type: ignore[arg-type]
        FakeBookingRepo(None),  # type: ignore[arg-type]
        clock=lambda: fixed_now - timedelta(days=1),
    )

    with pytest.raises(BookingNotFoundError):
        service.cancel_booking(user_id=1, booking_id=42)
