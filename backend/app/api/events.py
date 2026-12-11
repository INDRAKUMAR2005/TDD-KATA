from flask import Blueprint, Response, jsonify, request

from app.api.auth import admin_required
from app.repositories.event_repository import EventRepository
from app.schemas.event_schema import EventSchema
from app.services.event_service import EventService

events_bp = Blueprint("events", __name__, url_prefix="/api/events")
_event_schema = EventSchema()


@events_bp.post("")
@admin_required
def create_event() -> tuple[Response, int]:
    """Create a new event (admin only)."""
    payload = _event_schema.load(request.get_json(silent=True) or {})
    service = EventService(EventRepository())
    event = service.create_event(payload)
    return jsonify(event.to_dict()), 201
