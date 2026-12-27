"""AI matching request, result, and dashboard schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MatchRequest(BaseModel):
    resume_id: int = Field(..., gt=0)
    job_id: int = Field(..., gt=0)


class QuickMatchRequest(BaseModel):
    resume_id: Optional[int] = Field(default=None, gt=0)
    job_title: str = Field(..., min_length=2, max_length=180)
    company_name: str = Field(default="", max_length=150)
    job_description: str = Field(..., min_length=10, max_length=20000)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    min_years_experience: float = Field(default=0.0, ge=0, le=50)


class MatchResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    resume_id: int
    resume_title: str = ""
    job_id: int
    job_title: str = ""
    company_name: str = ""
    match_score: float
    skill_score: float
    experience_score: float
    semantic_score: float
    threshold_used: float
    decision: str
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    partial_skills: List[str] = []
    experience_analysis: str = ""
    candidate_years_experience: float = 0.0
    required_years_experience: float = 0.0
    experience_met: bool = True
    rejection_reason: str = ""
    candidate_experiences: List[dict] = []
    explanation: str = ""
    recommendations: List[str] = []
    engine_used: str = "hybrid-tfidf-taxonomy"
    created_at: datetime


class DashboardStatsResponse(BaseModel):
    total_resumes: int
    total_skills: int
    total_experiences: int
    total_years_experience: float
    total_jobs: int
    total_matches: int
    accepted_count: int
    rejected_count: int
    average_score: float
    best_score: float
    acceptance_threshold: float
    recent_matches: List[MatchResultResponse] = []
