# Project Requirements — AI-Powered Resume Matcher

## 1. Resume & Job Description Management
- Upload resumes in **PDF** (`.pdf`) and **DOCX** (`.docx`) formats with signature & size validation.
- Automatically parse resume text, extract skills, and estimate years of experience.
- Add, edit, bulk-add, and remove candidate skills with category and proficiency.
- Add, update, and delete professional experience entries (role, company, years, dates, description).
- Create, edit, and delete job descriptions with required/preferred skills and minimum experience.

## 2. Secure Authentication & Verified Emails
- Email/password Sign-Up & Sign-In backed by `scrypt` password hashing and HS256 JWT tokens.
- Genuine email verification: rejects invalid syntax, disposable/throwaway domains, and optional DNS check.
- Blocks sign-in for unverified local accounts until email verification token is confirmed.
- Google OAuth 2.0 Sign-In & Sign-Up endpoint validating Google ID tokens and strictly requiring `email_verified=true`.
- All verified user records persisted in relational database tables.

## 3. AI Resume Matching Engine
- Hybrid scoring pipeline combining:
  - **Skill Alignment (55%)**: exact, canonical synonym, and cluster-related partial matching.
  - **Experience Fit (25%)**: compares total/parsed years and role-title relevance.
  - **Semantic Similarity (20%)**: TF-IDF bigram cosine + token recall (with pluggable SentenceTransformers support).

## 4. Acceptance & Rejection Decision
- Score **>= 75%**: displays **`ACCEPTED`**.
- Score **< 75%**: displays **`REJECTED`**.
- Full breakdown of matched skills, partial/related skills, missing skills, experience comparison, plain-language explanation, and actionable recommendations.

## 5. Architecture
- Completely decoupled FastAPI backend (layered into `config`, `models`, `schemas`, `controllers`, `services`, `routes`, `utils`, `ml`) and React + Vite frontend communicating over REST APIs.
