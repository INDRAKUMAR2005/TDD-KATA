# Backend Setup (Local PostgreSQL & Python)

## 1. Create Local PostgreSQL Role & Databases

Edit `backend/scripts/create_databases.sql` locally to replace `'your_password'` (do not commit your real password), or run it as-is and update the password afterward:

```powershell
psql -U postgres -f backend/scripts/create_databases.sql
```

This creates:
- Role: `event_booking_user`
- Development database: `event_booking`
- Test database: `event_booking_test`

## 2. Python Virtual Environment

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
```

## 3. Environment Variables

Copy `.env.example` to `.env` and fill in your local values:

```powershell
Copy-Item .env.example .env
```
