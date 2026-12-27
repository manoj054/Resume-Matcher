"""Application settings loaded from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    return default if raw is None else raw.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    APP_NAME = os.getenv("APP_NAME", "AI-Powered Resume Matcher")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = _bool("DEBUG", True)
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'ai_resume_matcher.db').as_posix()}")

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-key-change-in-production")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    MATCH_ACCEPTANCE_THRESHOLD = float(os.getenv("MATCH_ACCEPTANCE_THRESHOLD", "75.0"))

    CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]

    _upload = Path(os.getenv("UPLOAD_DIR", "app/uploads/resumes"))
    UPLOAD_DIR = _upload if _upload.is_absolute() else BASE_DIR / _upload
    MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    ENABLE_DNS_EMAIL_CHECK = _bool("ENABLE_DNS_EMAIL_CHECK", False)
    EXPOSE_DEV_VERIFICATION_TOKEN = _bool("EXPOSE_DEV_VERIFICATION_TOKEN", True)
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", "noreply@airesumematcher.local")
    SMTP_USE_TLS = _bool("SMTP_USE_TLS", True)

    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
    USE_SENTENCE_TRANSFORMERS = _bool("USE_SENTENCE_TRANSFORMERS", False)
    EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
