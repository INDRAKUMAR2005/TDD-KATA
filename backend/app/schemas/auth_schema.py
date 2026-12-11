from marshmallow import Schema, fields, validate

MIN_NAME_LENGTH = 1
MAX_NAME_LENGTH = 120
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


class RegisterSchema(Schema):
    """Validation schema for user registration requests."""

    name = fields.String(
        required=True,
        validate=validate.Length(min=MIN_NAME_LENGTH, max=MAX_NAME_LENGTH),
    )
    email = fields.Email(required=True)
    password = fields.String(
        required=True,
        validate=validate.Length(min=MIN_PASSWORD_LENGTH, max=MAX_PASSWORD_LENGTH),
    )


class LoginSchema(Schema):
    """Validation schema for user login requests."""

    email = fields.Email(required=True)
    password = fields.String(
        required=True,
        validate=validate.Length(min=1, max=MAX_PASSWORD_LENGTH),
    )


class ProfileUpdateSchema(Schema):
    """Validation schema for updating user profile details."""

    name = fields.String(
        required=True,
        validate=validate.Length(min=MIN_NAME_LENGTH, max=MAX_NAME_LENGTH),
    )
    phone = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=32),
    )
    location = fields.String(
        required=False,
        allow_none=True,
        validate=validate.Length(max=120),
    )
