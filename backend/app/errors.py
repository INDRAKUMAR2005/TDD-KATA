from flask import Flask, Response, jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException


class DomainError(Exception):
    """Base exception for all business-rule violations."""

    code = "DOMAIN_ERROR"
    status_code = 400

    def __init__(
        self,
        message: str,
        code: str | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code


class DuplicateEmailError(DomainError):
    """Raised when registering an email that already exists."""

    code = "DUPLICATE_EMAIL"
    status_code = 409


class InvalidCredentialsError(DomainError):
    """Raised when email or password verification fails."""

    code = "INVALID_CREDENTIALS"
    status_code = 401


class ForbiddenError(DomainError):
    """Raised when a user lacks permission for an action."""

    code = "FORBIDDEN"
    status_code = 403


class DuplicateEventCodeError(DomainError):
    """Raised when an event code already exists."""

    code = "DUPLICATE_EVENT_CODE"
    status_code = 409


class EventNotFoundError(DomainError):
    """Raised when a requested event does not exist."""

    code = "EVENT_NOT_FOUND"
    status_code = 404


class InsufficientSeatsError(DomainError):
    """Raised when requested tickets exceed available seats."""

    code = "INSUFFICIENT_SEATS"
    status_code = 409


class EventAlreadyStartedError(DomainError):
    """Raised when booking or cancelling an event that already started."""

    code = "EVENT_ALREADY_STARTED"
    status_code = 400


class EventHasBookingsError(DomainError):
    """Raised when deleting an event that still has confirmed bookings."""

    code = "EVENT_HAS_BOOKINGS"
    status_code = 409


class BookingNotFoundError(DomainError):
    """Raised when a requested booking does not exist."""

    code = "BOOKING_NOT_FOUND"
    status_code = 404


class BookingAlreadyCancelledError(DomainError):
    """Raised when attempting to cancel an already cancelled booking."""

    code = "BOOKING_ALREADY_CANCELLED"
    status_code = 409


class NotBookingOwnerError(DomainError):
    """Raised when a user tries to modify another user's booking."""

    code = "FORBIDDEN"
    status_code = 403


def _error_response(code: str, message: str, status_code: int) -> tuple[Response, int]:
    payload = {"error": {"code": code, "message": message}}
    return jsonify(payload), status_code


def register_error_handlers(app: Flask) -> None:
    """Register centralized JSON error handlers on the Flask app."""

    @app.errorhandler(DomainError)
    def handle_domain_error(error: DomainError) -> tuple[Response, int]:
        return _error_response(error.code, error.message, error.status_code)

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError) -> tuple[Response, int]:
        return _error_response("VALIDATION_ERROR", str(error.messages), 400)

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> tuple[Response, int]:
        code = error.name.upper().replace(" ", "_")
        return _error_response(code, error.description or error.name, error.code or 500)


def register_jwt_error_handlers(jwt: object) -> None:
    """Register consistent JSON error responses for JWT failures."""

    @jwt.unauthorized_loader  # type: ignore[attr-defined]
    def handle_missing_token(reason: str) -> tuple[Response, int]:
        return _error_response("UNAUTHORIZED", reason, 401)

    @jwt.invalid_token_loader  # type: ignore[attr-defined]
    def handle_invalid_token(reason: str) -> tuple[Response, int]:
        return _error_response("INVALID_TOKEN", reason, 401)

    @jwt.expired_token_loader  # type: ignore[attr-defined]
    def handle_expired_token(_header: dict, _payload: dict) -> tuple[Response, int]:
        return _error_response("TOKEN_EXPIRED", "Token has expired.", 401)
