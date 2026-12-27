"""AI Match Result ORM model."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base, utcnow


class MatchResult(Base):
    __tablename__ = "match_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id: Mapped[int] = mapped_column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id: Mapped[int] = mapped_column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    skill_score: Mapped[float] = mapped_column(Float, nullable=False)
    experience_score: Mapped[float] = mapped_column(Float, nullable=False)
    semantic_score: Mapped[float] = mapped_column(Float, nullable=False)
    threshold_used: Mapped[float] = mapped_column(Float, default=75.0, nullable=False)
    decision: Mapped[str] = mapped_column(String(16), nullable=False)
    matched_skills_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    missing_skills_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    partial_skills_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    experience_analysis: Mapped[str] = mapped_column(Text, default="", nullable=False)
    candidate_years_experience: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    required_years_experience: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    experience_met: Mapped[bool] = mapped_column(default=True, nullable=False)
    rejection_reason: Mapped[str] = mapped_column(Text, default="", nullable=False)
    candidate_experiences_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    recommendations_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    engine_used: Mapped[str] = mapped_column(String(64), default="hybrid-tfidf-taxonomy", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="match_results")
    resume = relationship("Resume", back_populates="match_results")
    job = relationship("JobDescription", back_populates="match_results")
