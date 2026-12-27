# AI-Powered Resume Matcher

Full-stack AI-Powered Resume Matcher built with a **FastAPI** backend and a **React + Vite** frontend.

## Features
- **Resume Upload & Parsing**: Upload PDF or DOCX resumes with magic-byte validation, automatic text extraction, skill detection, and years-of-experience estimation.
- **Skills & Experience Management**: Full CRUD for candidate skills (with proficiency & categories) and professional experience (job role, company, years, dates, description).
- **Job Descriptions**: Create and manage job postings with required/preferred skills and minimum experience (auto-extracts skills from pasted JD text if omitted).
- **Verified User Authentication**:
  - Local registration & login with genuine email validation (syntax + disposable domain rejection + optional DNS verification).
  - Mandatory email verification before login is permitted.
  - **Google Sign-In / Sign-Up** validating OAuth 2.0 ID tokens and strictly requiring `email_verified=true`.
  - Secure `scrypt` password hashing and JWT Bearer authorization.
- **AI Resume Matching Engine**: Hybrid weighted scoring across **Skills (55%)**, **Experience (25%)**, and **Semantic Similarity (20%)** using canonical synonym mapping, technology cluster matching, and TF-IDF bigram cosine similarity (plus optional `sentence-transformers`).
- **Automatic Decision Threshold**:
  - **75% or above** → **`ACCEPTED`**
  - **Below 75%** → **`REJECTED`**
  - Explains matched skills, partial/related skills, missing skills, experience comparison, and recommendations.

## Quick Start

### 1. Backend (FastAPI + PostgreSQL)

**Option A — Using `uv` (Recommended):**
```powershell
cd AI-Resume-Matcher/backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

**Option B — Using `pip` / venv:**
```powershell
cd AI-Resume-Matcher/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Database (`backend/.env`): `DATABASE_URL=postgresql://postgres:1234@localhost:5432/AI`
API docs: http://localhost:8000/docs

### 2. Frontend (React + Vite)
```powershell
cd AI-Resume-Matcher/frontend
npm install
npm run dev
```
App UI: http://localhost:5173

### 3. Run Backend Tests
```powershell
cd AI-Resume-Matcher/backend
uv run pytest -v
```

## Enabling Live Google Sign-In
1. Create an OAuth 2.0 Client ID (Web Application) in Google Cloud Console.
2. Add `http://localhost:5173` as an Authorized JavaScript Origin.
3. Set `GOOGLE_CLIENT_ID` in `backend/.env` and `VITE_GOOGLE_CLIENT_ID` in `frontend/.env`.
4. Restart both servers.

## Documentation
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Project Requirements](docs/PROJECT_REQUIREMENTS.md)
- [Database Schema](database/schema.sql)
