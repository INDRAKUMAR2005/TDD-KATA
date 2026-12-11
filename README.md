# StagePass — Event Ticket Booking System (TDD Kata)

A full-stack Event Ticket Booking System built using strict **Test-Driven Development (Red → Green → Refactor)**, clean layered architecture (`routes → services → repositories`), PostgreSQL row-level locking (`SELECT ... FOR UPDATE`), and a modern React + TypeScript + Tailwind CSS frontend.

- **Live Frontend:** https://tdd-kata-frontend.vercel.app
- **Live Backend Health:** https://tdd-kata-backend.vercel.app/api/health

---

## Tech Stack

### Backend (`/backend`)
- **Python 3.11+**, **Flask 3** (Application Factory + Blueprints)
- **PostgreSQL** with **SQLAlchemy 2.x**, **Flask-SQLAlchemy**, **psycopg2-binary**, **Flask-Migrate (Alembic)**
- **Flask-JWT-Extended** (JWT auth) + **Werkzeug** (`generate_password_hash` / `check_password_hash`)
- **Marshmallow** (request & query validation)
- **Flask-CORS**, **python-dotenv**, **gunicorn**
- **pytest**, **pytest-cov**, **pytest-flask**, **ruff**, **black**

### Frontend (`/frontend`)
- **React 18** + **Vite** + **TypeScript** (strict mode, zero `any`)
- **Tailwind CSS** (custom design tokens, dark mode, responsive mobile-first grid)
- **React Router v6**, **TanStack Query v5**, **React Hook Form + Zod**, **Axios**, **lucide-react**, **sonner**
- **Vitest** + **React Testing Library** + **MSW (Mock Service Worker)**

---

## Architecture

```text
HTTP Request
   │
   ▼
app/api/*.py          (Thin Blueprints: parse/validate via Marshmallow, return JSON)
   │
   ▼
app/services/*.py     (Business rules, injectable Clock, transaction boundaries)
   │
   ▼
app/repositories/*.py (SQLAlchemy 2.x queries & SELECT ... FOR UPDATE row locking)
   │
   ▼
PostgreSQL            (UNIQUE, CHECK constraints, indexes, ACID transactions)
```

- **Central Error Handling (`app/errors.py`)**: All domain, validation, JWT, and HTTP errors return a consistent JSON contract:
  ```json
  { "error": { "code": "INSUFFICIENT_SEATS", "message": "Not enough seats available." } }
  ```
- **Concurrency Control**: `BookingService.book_tickets` and `cancel_booking` lock the target `events` row with `SELECT ... FOR UPDATE` (`with_for_update()`) inside a single transaction so concurrent bookings cannot oversell.
- **Price Snapshotting**: `Booking.total_price` stores `ticket_price * tickets` at booking time; later price edits never alter historical bookings.
- **Safe Event Deletion**: Deleting an event that has confirmed bookings is blocked with `409 EVENT_HAS_BOOKINGS` to preserve user booking history.

---

## Local Setup

### 1. Database Setup
Run against local PostgreSQL (or configure your managed PostgreSQL / Supabase connection string in `backend/.env`):
```powershell
psql -U postgres -f backend/scripts/create_databases.sql
```

### 2. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
Copy-Item .env.example .env
# Edit backend/.env with your DATABASE_URL, TEST_DATABASE_URL, and JWT_SECRET_KEY
```

Run migrations, seed sample events, create an admin user, and start the API:
```powershell
flask --app wsgi db upgrade
flask --app wsgi seed-events
flask --app wsgi create-admin
flask --app wsgi run --port 5000
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
Copy-Item .env.example .env
# Ensure VITE_API_URL=http://localhost:5000/api
npm run dev
```

---

## Deploying to Vercel

This repository includes deployment configs for both apps:
- **Frontend (`frontend/vercel.json`)**:
  1. Import the repo in Vercel and set **Root Directory** to `frontend`.
  2. Set Environment Variable `VITE_API_URL` to your deployed backend `/api` URL.
  3. Deploy (`npm run build` outputs `dist/` and `vercel.json` rewrites SPA routes to `/index.html`).
- **Backend (`backend/vercel.json` & `backend/Procfile`)**:
  1. Import the repo as a second Vercel project (Root Directory: `backend`) or deploy to Render/Railway using `gunicorn wsgi:app`.
  2. Set `DATABASE_URL`, `JWT_SECRET_KEY`, `FLASK_ENV=production`, and `CORS_ORIGINS=https://your-frontend.vercel.app`.

---

## API Reference (`/api`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Public | Service liveness check |
| `POST` | `/api/auth/register` | Public | Register standard user (`role=user`) and return JWT |
| `POST` | `/api/auth/login` | Public | Authenticate user and return JWT |
| `POST` | `/api/events` | Admin | Create a new event (`409` on duplicate `code`) |
| `GET` | `/api/events` | JWT | List upcoming events (paginated, sorted by `starts_at`) |
| `GET` | `/api/events/search` | JWT | Search by `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`, `sort` |
| `GET` | `/api/events/:id` | JWT | Fetch single event details |
| `PUT` | `/api/events/:id` | Admin | Update event details (`409` on conflicting `code`) |
| `DELETE` | `/api/events/:id` | Admin | Delete event (`409` if confirmed bookings exist) |
| `POST` | `/api/events/:id/book` | JWT | Book `{"tickets": n}` atomically with row lock |
| `POST` | `/api/events/:id/add-seats` | Admin | Add `{"seats": n}` to available seats |
| `GET` | `/api/bookings/me` | JWT | List authenticated user's bookings |
| `POST` | `/api/bookings/:id/cancel` | JWT (Owner) | Cancel confirmed booking before start and restore seats |

---

## Running Tests & Reports

### Backend
```powershell
cd backend
.\.venv\Scripts\pytest.exe --cov=app --cov-report=term-missing --cov-report=html --junitxml=../docs/test-report/backend-junit.xml -v
```

### Frontend
```powershell
cd frontend
npm run lint
npm test
npm run build
```

Test reports are stored under `docs/test-report/`, and interview/architecture notes are maintained in [docs/INTERVIEW_NOTES.md](docs/INTERVIEW_NOTES.md).

---

## Screenshots
*(Capture and save screenshots to `docs/screenshots/` — e.g. `01-login.png`, `02-dashboard.png`, `03-booking-modal.png`, `04-my-bookings.png`, `05-admin.png` — and link them here:)*
- `docs/screenshots/01-login.png` — Login & validation
- `docs/screenshots/02-dashboard.png` — Upcoming events dashboard with search & category filters
- `docs/screenshots/03-booking-modal.png` — Booking modal with ticket stepper and live total
- `docs/screenshots/04-my-bookings.png` — My Bookings & cancellation dialog
- `docs/screenshots/05-admin.png` — Admin event management table

---

## My AI Usage
- **AI Tools Used:** Gemini in Antigravity IDE (pair-programming assistant).
- **How I Used Them:**
  - Planned each implementation phase before writing code and kept a living architecture log in [docs/INTERVIEW_NOTES.md](docs/INTERVIEW_NOTES.md).
  - Followed strict **Red → Green → Refactor** TDD on the backend: wrote failing `pytest` integration/unit tests first, implemented the minimal Flask/SQLAlchemy code to pass, and refactored into clean layers (`routes → services → repositories`) with `PasswordService` and `event_query_builder.py`.
  - Generated the React + TypeScript + Tailwind CSS frontend components, Zod form schemas, Vitest + MSW tests, and Vercel deployment configs (`frontend/vercel.json`, `backend/vercel.json`).
  - Exported the full, unedited AI session transcript (with database credentials redacted) to [prompts/antigravity_session.jsonl](prompts/antigravity_session.jsonl).
- **Reflection:** Using strict TDD as a guardrail made AI-generated code safe and verifiable—every business rule (unique event codes, `SELECT ... FOR UPDATE` concurrency control, price snapshotting, and cancellation seat restoration) was proven by real PostgreSQL tests before moving forward. Keeping functions small, typed, and linted (`ruff`, `black`, `eslint`, `tsc`) ensured every line remained readable and interview-ready.
