from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.auth import admin_required
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.booking_schema import AddSeatsSchema, BookEventSchema
from app.schemas.event_schema import EventSchema, EventSearchSchema
from app.services.booking_service import BookingService
from app.services.event_service import DEFAULT_PAGE, DEFAULT_PER_PAGE, EventService

events_bp = Blueprint("events", __name__, url_prefix="/api/events")
_event_schema = EventSchema()
_search_schema = EventSearchSchema()
_book_schema = BookEventSchema()
_add_seats_schema = AddSeatsSchema()


@events_bp.post("")
@admin_required
def create_event() -> tuple[Response, int]:
    """Create a new event (admin only)."""
    payload = _event_schema.load(request.get_json(silent=True) or {})
    service = EventService(EventRepository())
    event = service.create_event(payload)
    return jsonify(event.to_dict()), 201


@events_bp.get("")
@jwt_required()
def list_upcoming_events() -> tuple[Response, int]:
    """List upcoming events with pagination."""
    page = request.args.get("page", default=DEFAULT_PAGE, type=int)
    per_page = request.args.get("per_page", default=DEFAULT_PER_PAGE, type=int)
    service = EventService(EventRepository())
    return jsonify(service.list_upcoming(page=page, per_page=per_page)), 200


@events_bp.get("/search")
@jwt_required()
def search_events() -> tuple[Response, int]:
    """Search upcoming events by name, venue, category, date, or price."""
    filters = _search_schema.load(request.args.to_dict())
    service = EventService(EventRepository())
    return jsonify(service.search_events(filters)), 200


@events_bp.get("/<int:event_id>")
@jwt_required()
def get_event(event_id: int) -> tuple[Response, int]:
    """Fetch a single event by ID."""
    service = EventService(EventRepository())
    event = service.get_event(event_id)
    return jsonify(event.to_dict()), 200


@events_bp.put("/<int:event_id>")
@admin_required
def update_event(event_id: int) -> tuple[Response, int]:
    """Update an existing event (admin only)."""
    payload = _event_schema.load(request.get_json(silent=True) or {})
    service = EventService(EventRepository())
    event = service.update_event(event_id, payload)
    return jsonify(event.to_dict()), 200


@events_bp.delete("/<int:event_id>")
@admin_required
def delete_event(event_id: int) -> tuple[str, int]:
    """Delete an existing event (admin only)."""
    service = EventService(EventRepository())
    service.delete_event(event_id)
    return "", 204


@events_bp.post("/<int:event_id>/book")
@jwt_required()
def book_event(event_id: int) -> tuple[Response, int]:
    """Book tickets for an upcoming event."""
    payload = _book_schema.load(request.get_json(silent=True) or {})
    user_id = int(get_jwt_identity())
    service = BookingService(EventRepository(), BookingRepository())
    booking = service.book_tickets(
        user_id=user_id, event_id=event_id, tickets=payload["tickets"]
    )
    return jsonify(booking.to_dict()), 201


@events_bp.post("/<int:event_id>/add-seats")
@admin_required
def add_seats(event_id: int) -> tuple[Response, int]:
    """Add seats to an existing event (admin only)."""
    payload = _add_seats_schema.load(request.get_json(silent=True) or {})
    service = EventService(EventRepository())
    event = service.add_seats(event_id=event_id, seats=payload["seats"])
    return jsonify(event.to_dict()), 200
