# AI-Powered Resume Matcher — Backend

FastAPI REST backend for user authentication (verified email + Google Sign-In), PDF/DOCX resume parsing, skills & experience management, job description tracking, and AI resume matching with a 75% acceptance threshold.

## Setup & Run (with `uv` — Recommended)

```powershell
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

Running tests with `uv`:
```powershell
uv run pytest -v
```

## Setup & Run (with `pip` / venv)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Interactive OpenAPI documentation is available at `http://localhost:8000/docs`.

## Database (PostgreSQL)

Configured in `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:1234@localhost:5432/AI
```
Tables are created automatically on startup (`init_db()`), or you can execute `../database/schema.sql` manually in PostgreSQL.

## Key Environment Variables (`backend/.env`)

- `DATABASE_URL` — PostgreSQL DSN (`postgresql://postgres:1234@localhost:5432/AI`)
- `SECRET_KEY` — Strong random JWT signing key
- `MATCH_ACCEPTANCE_THRESHOLD` — Default `75.0`
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` — Enable live Google OAuth 2.0 Sign-In
- `ENABLE_DNS_EMAIL_CHECK` — Set `true` in production to reject domains without DNS records
- `EXPOSE_DEV_VERIFICATION_TOKEN` — Set `false` in production (use SMTP credentials instead)
