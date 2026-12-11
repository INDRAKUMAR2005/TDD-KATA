# Interview Notes — Event Ticket Booking System

This document captures architectural decisions, trade-offs, and implementation details so every line of the system can be explained clearly in a technical interview.

## 1. Architecture Overview (Phase 1)
- **Layered Backend**: `routes (thin controllers) -> services (business rules) -> repositories (DB access)`.
- **Application Factory (`create_app`)**: Delays extension initialization (`db`, `migrate`, `jwt`, `cors`) until app creation so `DevConfig`, `TestConfig`, and `ProdConfig` can be swapped cleanly without global state side effects.
- **Central Error Handling (`app/errors.py`)**: All `DomainError` subclasses, Marshmallow `ValidationError`s, and `HTTPException`s serialize to a uniform `{"error": {"code": "...", "message": "..."}}` JSON envelope.
- **Real PostgreSQL in Tests**: Tests run against a real PostgreSQL instance (`event_booking_test` locally/CI, or an isolated `TEST_DB_SCHEMA=test` schema when sharing a managed Postgres instance like Supabase) rather than SQLite, ensuring `CHECK`, `UNIQUE`, timezone-aware `TIMESTAMP`, and `SELECT ... FOR UPDATE` row locking behave identically to production.
- **Per-Test Isolation (`conftest.py`)**: Each test runs inside an outer SQLAlchemy connection transaction that rolls back after the test, keeping tests fast and independent.
- **URL Normalization (`_normalize_db_url`)**: Converts `postgresql://` and `postgres://` to `postgresql+psycopg2://` so SQLAlchemy 2.1+ explicitly uses `psycopg2-binary` across local, Supabase, and CI environments.

## 2. Authentication & Security (Phase 2)
- **Password Hashing (`PasswordService`)**: Uses `werkzeug.security.generate_password_hash` and `check_password_hash` (salted hash + constant-time verification). Isolated in `PasswordService` and injected into `AuthService` for single responsibility and easy unit testing.
- **JWT Flow (`Flask-JWT-Extended`)**:
  - `POST /api/auth/register` and `POST /api/auth/login` issue a signed JWT with `sub = str(user.id)` and `role` in additional claims.
  - Missing, malformed, or expired tokens return a uniform `401` JSON envelope via `register_jwt_error_handlers`.
- **Privilege Escalation Prevention**:
  - `RegisterSchema` rejects unknown fields (including `role`), and `AuthService.register` hardcodes `UserRole.USER`.
  - Admin accounts are created exclusively via `flask create-admin`.
  - `@admin_required` verifies the JWT and enforces `claims["role"] == "admin"`, returning `403 FORBIDDEN` for normal users.

## 3. Domain Rules & Concurrency Control (Phases 3–6)
- **Injectable Clock (`app/clock.py`)**: `EventService` accepts a `clock: Callable[[], datetime] = utc_now` parameter instead of calling `datetime.now()` inline, making "upcoming" and "past event" tests deterministic.
- **Database Constraints & Indexes (`Event`)**: Enforces `UNIQUE(code)`, `CHECK(seats_available >= 0)`, `CHECK(ticket_price >= 0)` at the PostgreSQL level in addition to Marshmallow validation, with indexes on `starts_at`, `category`, and `venue`.
- **Unique Event Code on Update**: `EventService.update_event` checks `existing.id != event.id` so an admin can edit an event's other fields while keeping its existing `code`, yet cannot collide with another event's `code` (`409 DUPLICATE_EVENT_CODE`).
- **Boolean vs Integer Validation**: Python's `bool` is a subclass of `int`, so `EventSchema` explicitly rejects booleans on `seats_available` alongside `strict=True`.

## 4. TDD Story & Trade-offs
*(Updated as each phase completes)*
