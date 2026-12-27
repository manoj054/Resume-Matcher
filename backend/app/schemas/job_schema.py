"""Job description schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class JobCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    company_name: str = Field(default="", max_length=150)
    description: str = Field(..., min_length=10, max_length=20000)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    min_years_experience: float = Field(default=0.0, ge=0, le=50)


class JobUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=180)
    company_name: Optional[str] = Field(default=None, max_length=150)
    description: Optional[str] = Field(default=None, min_length=10, max_length=20000)
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    min_years_experience: Optional[float] = Field(default=None, ge=0, le=50)


class JobResponse(JobCreateRequest):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
