from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from marshmallow import Schema, ValidationError, fields, post_load, validate

from app.models.event import EventCategory

MAX_CODE_LENGTH = 64
MAX_TEXT_LENGTH = 200
VALID_CATEGORIES = [category.value for category in EventCategory]


def _ensure_not_bool(value: object) -> None:
    if isinstance(value, bool):
        raise ValidationError("Must be a whole number, not a boolean.")


class EventSchema(Schema):
    """Validation schema for creating or updating an event."""

    code = fields.String(
        required=True, validate=validate.Length(min=1, max=MAX_CODE_LENGTH)
    )
    name = fields.String(
        required=True, validate=validate.Length(min=1, max=MAX_TEXT_LENGTH)
    )
    venue = fields.String(
        required=True, validate=validate.Length(min=1, max=MAX_TEXT_LENGTH)
    )
    category = fields.String(required=True, validate=validate.OneOf(VALID_CATEGORIES))
    starts_at = fields.DateTime(required=True)
    ticket_price = fields.Decimal(
        required=True,
        places=2,
        validate=validate.Range(min=Decimal("0.00")),
    )
    seats_available = fields.Integer(
        required=True,
        strict=True,
        validate=[_ensure_not_bool, validate.Range(min=0)],
    )

    @post_load
    def normalize_fields(self, data: dict[str, Any], **_kwargs: Any) -> dict[str, Any]:
        """Normalize string fields and ensure starts_at is timezone-aware UTC."""
        data["code"] = data["code"].strip()
        data["name"] = data["name"].strip()
        data["venue"] = data["venue"].strip()
        starts_at: datetime = data["starts_at"]
        if starts_at.tzinfo is None:
            data["starts_at"] = starts_at.replace(tzinfo=UTC)
        else:
            data["starts_at"] = starts_at.astimezone(UTC)
        return data


SORT_CHOICES = ("date_asc", "date_desc", "price_asc", "price_desc")


class EventSearchSchema(Schema):
    """Validation schema for event search query parameters."""

    name = fields.String(required=False)
    venue = fields.String(required=False)
    category = fields.String(required=False, validate=validate.OneOf(VALID_CATEGORIES))
    date_from = fields.Date(required=False)
    date_to = fields.Date(required=False)
    min_price = fields.Decimal(
        required=False, places=2, validate=validate.Range(min=Decimal("0.00"))
    )
    max_price = fields.Decimal(
        required=False, places=2, validate=validate.Range(min=Decimal("0.00"))
    )
    sort = fields.String(load_default="date_asc", validate=validate.OneOf(SORT_CHOICES))
    page = fields.Integer(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Integer(load_default=12, validate=validate.Range(min=1, max=50))
