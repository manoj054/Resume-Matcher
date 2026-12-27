"""Resume schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    original_filename: str
    file_type: str
    file_size_bytes: int
    extracted_skills: List[str] = []
    extracted_years_experience: Optional[float] = None
    parsed_text_preview: str = ""
    is_primary: bool
    uploaded_at: datetime
    updated_at: datetime


class ResumeDetailResponse(ResumeResponse):
    parsed_text: str = ""


class ResumeUpdateRequest(BaseModel):
    title: Optional[str] = None
    is_primary: Optional[bool] = None
