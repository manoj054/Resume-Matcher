"""SQLAlchemy engine, session factory, base class, and DB initializer."""

from datetime import datetime, timezone
import importlib.util
from typing import Generator

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config.settings import settings


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _normalize_url(url: str) -> str:
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    if url.startswith("postgresql://") and not importlib.util.find_spec("psycopg2"):
        for pkg, driver in (("pg8000", "postgresql+pg8000://"), ("psycopg", "postgresql+psycopg://")):
            if importlib.util.find_spec(pkg):
                return driver + url[len("postgresql://") :]
    return url


_db_url = _normalize_url(settings.DATABASE_URL)
_is_sqlite = _db_url.startswith("sqlite")
engine = create_engine(_db_url, connect_args={"check_same_thread": False} if _is_sqlite else {}, pool_pre_ping=True, future=True)

if _is_sqlite:
    @event.listens_for(engine, "connect")
    def _enable_fk(conn, _rec) -> None:
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _ensure_match_result_columns()


def _ensure_match_result_columns() -> None:
    """Safely add new columns to existing PostgreSQL/SQLite tables."""
    ts_ddl = "TIMESTAMP WITH TIME ZONE" if not _is_sqlite else "DATETIME"
    upgrades = {
        "match_results": [
            ("candidate_years_experience", "DOUBLE PRECISION NOT NULL DEFAULT 0.0" if not _is_sqlite else "REAL NOT NULL DEFAULT 0.0"),
            ("required_years_experience", "DOUBLE PRECISION NOT NULL DEFAULT 0.0" if not _is_sqlite else "REAL NOT NULL DEFAULT 0.0"),
            ("experience_met", "BOOLEAN NOT NULL DEFAULT TRUE" if not _is_sqlite else "INTEGER NOT NULL DEFAULT 1"),
            ("rejection_reason", "TEXT NOT NULL DEFAULT ''"),
            ("candidate_experiences_json", "TEXT NOT NULL DEFAULT '[]'"),
        ],
        "users": [
            ("reset_token", "VARCHAR(255) UNIQUE"),
            ("reset_token_expires_at", ts_ddl),
        ],
    }
    inspector = inspect(engine)
    with engine.begin() as conn:
        for table, cols in upgrades.items():
            existing = {c["name"] for c in inspector.get_columns(table)}
            for name, ddl in cols:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
