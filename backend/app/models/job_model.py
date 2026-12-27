"""Job Description ORM model."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base, utcnow


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    company_name: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    preferred_skills_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    min_years_experience: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="jobs")
    match_results = relationship("MatchResult", back_populates="job", cascade="all, delete-orphan")
