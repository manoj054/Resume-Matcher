"""Experience schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ExperienceCreateRequest(BaseModel):
    job_role: str = Field(..., min_length=2, max_length=150)
    company_name: str = Field(..., min_length=1, max_length=150)
    years_of_experience: float = Field(..., ge=0, le=60)
    start_date: Optional[str] = Field(default=None, max_length=32)
    end_date: Optional[str] = Field(default=None, max_length=32)
    is_current: bool = False
    description: str = Field(default="", max_length=3000)


class ExperienceUpdateRequest(BaseModel):
    job_role: Optional[str] = Field(default=None, min_length=2, max_length=150)
    company_name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    years_of_experience: Optional[float] = Field(default=None, ge=0, le=60)
    start_date: Optional[str] = Field(default=None, max_length=32)
    end_date: Optional[str] = Field(default=None, max_length=32)
    is_current: Optional[bool] = None
    description: Optional[str] = Field(default=None, max_length=3000)


class ExperienceResponse(ExperienceCreateRequest):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
