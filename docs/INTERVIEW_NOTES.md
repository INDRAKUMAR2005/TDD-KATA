# Interview Notes — TicketBooking (Event Ticket Booking System)

A concise walkthrough of every layer, file, design decision, and trade-off so you can explain any part of the codebase clearly in a technical interview.

---

## 1. Repository Map (Clean & Modular)

### Backend (`backend/app/`) — Layered Architecture (`Routes → Services → Repositories`)
- `app/__init__.py` — Application Factory (`create_app`) that loads `DevConfig`/`TestConfig`/`ProdConfig`, initializes extensions, registers central error/JWT handlers, CLI commands, and blueprints.
- `app/config.py` — Environment configs, `_normalize_db_url()` (rewrites `postgresql://` → `postgresql+psycopg2://`), and `CORS_ORIGINS` normalization (strips trailing slashes).
- `app/extensions.py` — Deferred SQLAlchemy, Migrate, JWTManager, and CORS instances.
- `app/errors.py` — Domain exceptions (`DuplicateEmailError`, `DuplicateEventCodeError`, `InsufficientSeatsError`, `EventAlreadyStartedError`, `EventHasBookingsError`, `BookingAlreadyCancelledError`, `NotBookingOwnerError`, etc.) and one central handler returning `{"error": {"code": "...", "message": "..."}}`.
- `app/clock.py` — Injectable `Clock` (`utc_now`) so "upcoming" and "past event" tests are deterministic.
- `app/cli.py` — `flask create-admin` (only way to create admins) and `flask seed-events` (idempotent sample data).
- `app/models/` — SQLAlchemy 2.x models with `StrEnum`s and PostgreSQL `UNIQUE` / `CHECK` constraints (`user.py`, `event.py`, `booking.py`).
- `app/schemas/` — Marshmallow request & query validation (`auth_schema.py`, `event_schema.py`, `booking_schema.py`), rejecting floats/booleans for ticket/seat counts and rejecting client-supplied `role`.
- `app/repositories/` — Pure SQLAlchemy data access (`user_repository.py`, `event_repository.py`, `event_query_builder.py`, `booking_repository.py`).
- `app/services/` — Pure business rules (`auth_service.py`, `password_service.py`, `event_service.py`, `booking_service.py`) accepting repositories via constructor injection (Dependency Inversion).
- `app/api/` — Thin Flask Blueprints (`auth.py`, `events.py`, `bookings.py`) + `@admin_required` decorator.

### Frontend (`frontend/src/`) — Feature-Organized React + TypeScript
- `types/api.ts` — Strict TypeScript interfaces matching backend JSON contracts (zero `any`).
- `lib/apiClient.ts` — Axios instance (`VITE_API_URL`) that attaches Bearer JWTs and triggers auto-logout on `401`.
- `context/` — `AuthContext.tsx` (persisted session + `isAdmin`) and `ThemeContext.tsx` (persisted dark mode).
- `components/ui/` — Reusable design-system primitives (`Button`, `Input`, `Select`, `Badge`, `Card`, `Modal`, `Skeleton`, `EmptyState`, `Stepper`, `Pagination`).
- `components/` — `Navbar`, `Footer`, `EventCard` (category accents, countdowns, sold-out/started guards), `BookingModal` (stepper + live total), `TicketPassModal` (printable pass + SVG barcode), `ProtectedRoute`, `ErrorBoundary`.
- `pages/` — Route-lazy-loaded pages (`LoginPage`, `RegisterPage`, `DashboardPage`, `MyBookingsPage`, `AdminPage`).

---

## 2. Core Technical Talking Points

1. **How `SELECT ... FOR UPDATE` Prevents Overselling**
   - In `BookingService.book_tickets` and `cancel_booking`, `EventRepository.get_by_id_for_update()` executes `SELECT ... FROM events WHERE id = :id FOR UPDATE`.
   - PostgreSQL acquires an exclusive row lock until the transaction commits or rolls back. Concurrent requests serialize on that row, so two users cannot read the same `seats_available` and oversell.
   - Proven by `test_concurrent_bookings_never_oversell` using `ThreadPoolExecutor(max_workers=2)` against real PostgreSQL.

2. **Why Booking Price Is Snapshotted**
   - `Booking.total_price` is stored at booking time (`event.ticket_price * tickets`). If an admin later updates `event.ticket_price`, historical bookings remain accurate.

3. **Why Time Is Injectable (`Clock`)**
   - Passing `clock: Callable[[], datetime] = utc_now` into `EventService` and `BookingService` lets unit tests freeze time without monkeypatching `datetime.now`.

4. **Authentication & Role Security**
   - `PasswordService` isolates Werkzeug salted hashing (`generate_password_hash` / `check_password_hash`).
   - `RegisterSchema` rejects unknown fields (including `role`), and `AuthService.register` hardcodes `UserRole.USER`. Admins are created only via `flask create-admin`.
   - `@admin_required` checks the `role` claim in the verified JWT (`401` if missing/invalid/expired, `403` if not admin).

5. **Why Real PostgreSQL in Tests (No SQLite)**
   - SQLite ignores `SELECT ... FOR UPDATE`, relaxes `CHECK` constraints/types, and handles timezones differently. Running `pytest` against a real PostgreSQL `test` schema with `TRUNCATE ... RESTART IDENTITY CASCADE` between tests catches real database issues—including multi-threaded locking.

6. **Safe Event Deletion**
   - `EventService.delete_event` blocks deleting events that have confirmed bookings (`409 EVENT_HAS_BOOKINGS`) instead of cascading deletes and erasing user ticket history.

---

## 3. TDD Story & Trade-offs
- **Red → Green → Refactor:** Every backend feature started with failing `pytest` tests (`test:`), followed by minimal implementation (`feat:`), and targeted refactoring (`refactor: PasswordService`, `event_query_builder.py`).
- **Trade-offs:**
  - *Offset pagination* (`page`/`per_page`) over cursor pagination: simpler for numbered UI pages; acceptable for moderate event counts.
  - *Synchronous Flask + row locking* over an async queue: simpler, ACID-guaranteed, and easy to reason about.
  - *Route-level `React.lazy` + 300ms search debounce + `keepPreviousData`*: keeps initial bundle small and avoids redundant API calls while typing.
