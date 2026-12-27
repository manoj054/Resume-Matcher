"""Skill schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SkillCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(default="Technical", max_length=64)
    proficiency: str = Field(default="Intermediate", max_length=32)
    years_used: Optional[float] = Field(default=None, ge=0, le=60)


class SkillUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    category: Optional[str] = Field(default=None, max_length=64)
    proficiency: Optional[str] = Field(default=None, max_length=32)
    years_used: Optional[float] = Field(default=None, ge=0, le=60)


class SkillResponse(SkillCreateRequest):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    source: str
    created_at: datetime
    updated_at: datetime
