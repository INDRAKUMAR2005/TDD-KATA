# TicketBooking — Event Ticket Booking System

A full-stack Event Ticket Booking System built with **strict Test-Driven Development (Red → Green → Refactor)**, layered backend architecture (`routes → services → repositories`), PostgreSQL row-level locking (`SELECT ... FOR UPDATE`), and a modern React + TypeScript + Tailwind CSS frontend.

- **Live App:** https://tdd-kata-frontend.vercel.app
- **Live API Health:** https://tdd-kata-backend.vercel.app/api/health
- **Author:** Indrakumar M (`indrakumar.m2005@gmail.com`)

---

## Tech Stack

- **Backend (`/backend`):** Python 3.11+, Flask 3, SQLAlchemy 2.x, PostgreSQL, Flask-Migrate (Alembic), Flask-JWT-Extended, Marshmallow, pytest (`pytest-cov`, `pytest-flask`), ruff, black
- **Frontend (`/frontend`):** React 18, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query, React Hook Form + Zod, Axios, lucide-react, sonner, Vitest + React Testing Library + MSW

---

## Architecture

- **Backend Layers:** `app/api/` (Blueprints) → `app/services/` (business rules + injectable `Clock`) → `app/repositories/` (SQLAlchemy queries + `SELECT ... FOR UPDATE`).
- **Central Error Format (`app/errors.py`):** All errors return `{"error": {"code": "...", "message": "..."}}`.
- **Business Rules Enforced:**
  - Unique event codes on create and update (`409 DUPLICATE_EVENT_CODE`).
  - Whole-number ticket counts (`1..seats_available`), rejecting floats/booleans/negatives.
  - Past events (`starts_at <= now`) cannot be booked or cancelled.
  - Booking price is snapshotted (`ticket_price * tickets`) at booking time.
  - Atomic booking & cancellation using `SELECT ... FOR UPDATE` to prevent overselling.
  - Events with confirmed bookings cannot be deleted (`409 EVENT_HAS_BOOKINGS`).

---

## Local Setup

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
Copy-Item .env.example .env
# Fill in DATABASE_URL, TEST_DATABASE_URL, and JWT_SECRET_KEY in backend/.env
flask --app wsgi db upgrade
flask --app wsgi seed-events
flask --app wsgi create-admin
flask --app wsgi run --port 5000
```

### 2. Frontend
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

---

## API Endpoints (`/api`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | Register user (`role=user`) and return JWT |
| `POST` | `/api/auth/login` | Public | Authenticate user and return JWT |
| `GET` / `PUT` | `/api/auth/me` | JWT | View or update user profile (`name`, `phone`, `location`) |
| `POST` | `/api/events` | Admin | Create event |
| `GET` | `/api/events` | JWT | List upcoming events (paginated, sorted by date) |
| `GET` | `/api/events/search` | JWT | Filter by name, venue, category, date range, price range |
| `PUT` | `/api/events/:id` | Admin | Update event |
| `DELETE` | `/api/events/:id` | Admin | Delete event (`409` if confirmed bookings exist) |
| `POST` | `/api/events/:id/book` | JWT | Book tickets (`{"tickets": n}`) |
| `POST` | `/api/events/:id/add-seats` | Admin | Add seats (`{"seats": n}`) |
| `GET` | `/api/bookings/me` | JWT | View logged-in user's bookings |
| `POST` | `/api/bookings/:id/cancel` | Owner | Cancel booking before start and restore seats |

---

## Test Report
- **Backend:** 44 passed, **97% coverage** — see [TEST_REPORT.md](docs/test-report/TEST_REPORT.md).
- **Frontend:** 6 passed (Vitest + RTL + MSW), 0 ESLint warnings, Vite production build clean.
- **Interview & Design Notes:** [INTERVIEW_NOTES.md](docs/INTERVIEW_NOTES.md).

---

## Screenshots
*(Save screenshots in `docs/screenshots/` and link them here:)*
- `docs/screenshots/01-login.png` — Login page
- `docs/screenshots/02-dashboard.png` — Events dashboard & filters
- `docs/screenshots/03-booking-modal.png` — Booking modal with stepper
- `docs/screenshots/04-my-bookings.png` — My Bookings & cancellation
- `docs/screenshots/05-admin.png` — Admin event management

---

## My AI Usage
- **AI Tools Used:** Gemini in Antigravity IDE.
- **How I Used Them:** Planned each phase before coding, followed strict Red → Green → Refactor TDD for backend endpoints and concurrency tests, scaffolded the React + TypeScript + Tailwind UI and Vitest/MSW tests, and debugged Vercel deployment configuration. Full unedited session history (with credentials redacted) is stored in [prompts/antigravity_session.jsonl](prompts/antigravity_session.jsonl).
- **Reflection:** Enforcing TDD before implementation kept every AI-generated change verifiable against real PostgreSQL constraints, and keeping functions small and typed made the codebase easy to review and explain.
