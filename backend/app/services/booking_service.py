from decimal import Decimal

from app.clock import Clock, utc_now
from app.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    InsufficientSeatsError,
    NotBookingOwnerError,
)
from app.extensions import db
from app.models.booking import Booking, BookingStatus
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingService:
    """Ticket booking and cancellation business rules."""

    def __init__(
        self,
        event_repository: EventRepository,
        booking_repository: BookingRepository,
        clock: Clock = utc_now,
    ) -> None:
        self._events = event_repository
        self._bookings = booking_repository
        self._clock = clock

    def book_tickets(self, user_id: int, event_id: int, tickets: int) -> Booking:
        """Atomically book tickets for an upcoming event using row-level locking."""
        try:
            event = self._events.get_by_id_for_update(event_id)
            if event is None:
                raise EventNotFoundError("Event not found.")
            if event.starts_at <= self._clock():
                raise EventAlreadyStartedError("Cannot book a past event.")
            if tickets > event.seats_available:
                raise InsufficientSeatsError("Not enough seats available.")

            event.seats_available -= tickets
            total_price = Decimal(event.ticket_price) * tickets
            booking = Booking(
                user_id=user_id,
                event_id=event_id,
                tickets=tickets,
                total_price=total_price,
                status=BookingStatus.CONFIRMED.value,
            )
            return self._bookings.create(booking)
        except Exception:
            db.session.rollback()
            raise

    def list_my_bookings(self, user_id: int) -> list[Booking]:
        """List all bookings belonging to the given user."""
        return self._bookings.list_by_user(user_id)

    def cancel_booking(self, user_id: int, booking_id: int) -> Booking:
        """Cancel an owned booking before event start and restore seats atomically."""
        try:
            booking = self._bookings.get_by_id(booking_id)
            if booking is None:
                raise BookingNotFoundError("Booking not found.")
            if booking.user_id != user_id:
                raise NotBookingOwnerError("You can only cancel your own bookings.")
            if booking.status == BookingStatus.CANCELLED.value:
                raise BookingAlreadyCancelledError("Booking is already cancelled.")

            event = self._events.get_by_id_for_update(booking.event_id)
            if event is None:
                raise EventNotFoundError("Event not found.")
            now = self._clock()
            if event.starts_at <= now:
                raise EventAlreadyStartedError(
                    "Cannot cancel a booking after the event has started."
                )

            booking.status = BookingStatus.CANCELLED.value
            booking.cancelled_at = now
            event.seats_available += booking.tickets
            self._bookings.commit()
            return booking
        except Exception:
            db.session.rollback()
            raise
