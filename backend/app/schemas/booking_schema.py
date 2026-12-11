from marshmallow import Schema, ValidationError, fields, validate


def _ensure_not_bool(value: object) -> None:
    if isinstance(value, bool):
        raise ValidationError("Must be a whole number, not a boolean.")


class BookEventSchema(Schema):
    """Validation schema for booking tickets."""

    tickets = fields.Integer(
        required=True,
        strict=True,
        validate=[_ensure_not_bool, validate.Range(min=1)],
    )


class AddSeatsSchema(Schema):
    """Validation schema for adding seats to an event."""

    seats = fields.Integer(
        required=True,
        strict=True,
        validate=[_ensure_not_bool, validate.Range(min=1)],
    )
