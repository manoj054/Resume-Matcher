# API Documentation — AI-Powered Resume Matcher

Base URL: `http://localhost:8000`
Interactive Swagger UI: `http://localhost:8000/docs`

All protected endpoints require header:
```http
Authorization: Bearer <access_token>
```

## Authentication (`/api/auth`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/api/auth/config` | Public | Returns Google Sign-In status and public client ID |
| `POST` | `/api/auth/register` | Public | Registers a user with genuine email validation and issues verification token |
| `POST` | `/api/auth/verify-email` | Public | Verifies email address using single-use token |
| `POST` | `/api/auth/resend-verification` | Public | Issues a fresh verification token for an unverified user |
| `POST` | `/api/auth/login` | Public | Authenticates verified users only and returns JWT |
| `POST` | `/api/auth/google` | Public | Verifies Google OAuth ID token (`email_verified=true` required) and returns JWT |

## User Profile (`/api/users`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/users/me` | Fetch authenticated user profile |
| `PUT` | `/api/users/me` | Update user's full name or avatar URL |

## Resumes (`/api/resumes`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/resumes/upload` | Upload PDF or DOCX (`multipart/form-data`), parse text, extract skills & years |
| `GET` | `/api/resumes` | List user's uploaded resumes |
| `GET` | `/api/resumes/{resume_id}` | Get full parsed text and metadata for a resume |
| `PUT` | `/api/resumes/{resume_id}` | Rename resume or mark it as primary |
| `DELETE` | `/api/resumes/{resume_id}` | Delete resume record and stored file |

## Skills (`/api/skills`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/skills` | List user's skills |
| `POST` | `/api/skills` | Add a new skill |
| `POST` | `/api/skills/bulk` | Bulk-add multiple skills |
| `PUT` | `/api/skills/{skill_id}` | Update skill name, category, proficiency, or years |
| `DELETE` | `/api/skills/{skill_id}` | Delete skill |

## Professional Experience (`/api/experiences`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/experiences` | List experience records |
| `POST` | `/api/experiences` | Add role, company, years, dates, and description |
| `PUT` | `/api/experiences/{experience_id}` | Update experience record |
| `DELETE` | `/api/experiences/{experience_id}` | Delete experience record |

## Job Descriptions (`/api/jobs`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/jobs` | List saved job descriptions |
| `POST` | `/api/jobs` | Create job description (auto-extracts skills if omitted) |
| `GET` | `/api/jobs/{job_id}` | Fetch single job description |
| `PUT` | `/api/jobs/{job_id}` | Update job description |
| `DELETE` | `/api/jobs/{job_id}` | Delete job description |

## AI Matching (`/api/matching`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/matching/dashboard` | Summary stats (accepted/rejected counts, avg/best score, recent matches) |
| `POST` | `/api/matching/analyze` | Match an existing `resume_id` against an existing `job_id` |
| `POST` | `/api/matching/quick-analyze` | Save a job description and immediately match against primary/selected resume |
| `GET` | `/api/matching/results` | List historical match evaluations |
| `GET` | `/api/matching/results/{match_id}` | Retrieve detailed match explanation and skill gap breakdown |
| `DELETE` | `/api/matching/results/{match_id}` | Delete a match result |

### Decision Rule
- `match_score >= 75.0` → **`ACCEPTED`**
- `match_score < 75.0` → **`REJECTED`**
