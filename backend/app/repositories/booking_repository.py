from sqlalchemy import select

from app.extensions import db
from app.models.booking import Booking


class BookingRepository:
    """Database access operations for Booking records."""

    def create(self, booking: Booking) -> Booking:
        """Persist a new booking and commit the enclosing transaction."""
        db.session.add(booking)
        db.session.commit()
        return booking

    def get_by_id(self, booking_id: int) -> Booking | None:
        """Fetch a booking by primary key."""
        return db.session.get(Booking, booking_id)

    def list_by_user(self, user_id: int) -> list[Booking]:
        """List all bookings belonging to a user, newest first."""
        stmt = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc())
        )
        return list(db.session.scalars(stmt).all())

    def commit(self) -> None:
        """Commit pending changes in the current transaction."""
        db.session.commit()
