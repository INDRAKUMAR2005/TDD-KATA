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
*(To be documented in Phase 2)*

## 3. Domain Rules & Concurrency Control (Phases 3–6)
*(To be documented in Phases 3–6)*

## 4. TDD Story & Trade-offs
*(Updated as each phase completes)*
