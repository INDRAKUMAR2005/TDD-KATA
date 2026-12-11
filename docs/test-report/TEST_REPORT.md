# Test & Coverage Report

## Backend Test Suite (`pytest`)
- **Command:** `pytest --cov=app --cov-report=term-missing --cov-report=html --junitxml=../docs/test-report/backend-junit.xml -v`
- **Database:** Real PostgreSQL (isolated `test` schema)
- **Result:** **44 passed** in 298.46s (0 failed, 0 skipped)
- **Total Coverage:** **97%** (673 statements, 22 missed)

### Coverage Breakdown

| Module | Stmts | Miss | Cover |
| :--- | ---: | ---: | ---: |
| `app/__init__.py` | 31 | 0 | 100% |
| `app/api/auth.py` | 34 | 0 | 100% |
| `app/api/bookings.py` | 20 | 0 | 100% |
| `app/api/events.py` | 68 | 0 | 100% |
| `app/cli.py` | 33 | 9 | 73% |
| `app/clock.py` | 5 | 0 | 100% |
| `app/config.py` | 26 | 3 | 88% |
| `app/errors.py` | 70 | 4 | 94% |
| `app/extensions.py` | 8 | 0 | 100% |
| `app/models/__init__.py` | 4 | 0 | 100% |
| `app/models/booking.py` | 27 | 0 | 100% |
| `app/models/event.py` | 27 | 0 | 100% |
| `app/models/user.py` | 17 | 0 | 100% |
| `app/repositories/booking_repository.py` | 15 | 0 | 100% |
| `app/repositories/event_query_builder.py` | 28 | 0 | 100% |
| `app/repositories/event_repository.py` | 39 | 0 | 100% |
| `app/repositories/user_repository.py` | 13 | 1 | 92% |
| `app/schemas/auth_schema.py` | 12 | 0 | 100% |
| `app/schemas/booking_schema.py` | 8 | 1 | 88% |
| `app/schemas/event_schema.py` | 41 | 2 | 95% |
| `app/services/auth_service.py` | 28 | 0 | 100% |
| `app/services/booking_service.py` | 53 | 2 | 96% |
| `app/services/event_service.py` | 60 | 0 | 100% |
| `app/services/password_service.py` | 6 | 0 | 100% |
| **TOTAL** | **673** | **22** | **97%** |

### Backend Static Checks
- `ruff check .` — **All checks passed**
- `black --check .` — **All files formatted cleanly**

---

## Frontend Test Suite (`Vitest` + `React Testing Library` + `MSW`)
- **Command:** `npm test` (`vitest run`)
- **Result:** **6 passed** (1 test file, 0 failed)
  1. `shows inline login validation errors for invalid inputs`
  2. `renders EventCard states for low seats, sold out, and started`
  3. `enforces stepper limits and updates live total in BookingModal`
  4. `enforces cancel visibility rules for bookings`
  5. `hides Admin link for normal users and redirects /admin to /`
  6. `redirects unauthenticated users to /login`

### Frontend Lint & Build
- `npm run lint` (`eslint src --ext ts,tsx --max-warnings 0`) — **0 errors, 0 warnings**
- `npm run build` (`tsc -b && vite build`) — **Built cleanly** (`dist/`)
