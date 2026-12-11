from flask import Blueprint, Response, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.services.booking_service import BookingService

bookings_bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")


@bookings_bp.get("/me")
@jwt_required()
def list_my_bookings() -> tuple[Response, int]:
    """Return all bookings for the authenticated user."""
    user_id = int(get_jwt_identity())
    service = BookingService(EventRepository(), BookingRepository())
    bookings = service.list_my_bookings(user_id)
    return jsonify({"items": [b.to_dict() for b in bookings]}), 200


@bookings_bp.post("/<int:booking_id>/cancel")
@jwt_required()
def cancel_booking(booking_id: int) -> tuple[Response, int]:
    """Cancel an owned booking and restore its seats."""
    user_id = int(get_jwt_identity())
    service = BookingService(EventRepository(), BookingRepository())
    booking = service.cancel_booking(user_id=user_id, booking_id=booking_id)
    return jsonify(booking.to_dict()), 200
