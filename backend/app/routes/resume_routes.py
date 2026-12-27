"""Resume upload and management API routes."""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers import resume_controller
from app.models.user_model import User
from app.schemas.resume_schema import (
    ResumeDetailResponse,
    ResumeResponse,
    ResumeUpdateRequest,
)
from app.utils.jwt_handler import get_current_user

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeDetailResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    title: Optional[str] = Form(default=None),
    auto_add_skills: bool = Form(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeDetailResponse:
    return await resume_controller.handle_upload_resume(
        db=db,
        user=current_user,
        file=file,
        title=title,
        auto_add_skills=auto_add_skills,
    )


@router.get("", response_model=List[ResumeResponse])
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[ResumeResponse]:
    return resume_controller.handle_list_resumes(db, current_user)


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeDetailResponse:
    return resume_controller.handle_get_resume(db, current_user, resume_id)


@router.put("/{resume_id}", response_model=ResumeResponse)
def update_resume(
    resume_id: int,
    payload: ResumeUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResumeResponse:
    return resume_controller.handle_update_resume(db, current_user, resume_id, payload)


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return resume_controller.handle_delete_resume(db, current_user, resume_id)
