"""Candidate professional experience API routes."""

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers import experience_controller
from app.models.user_model import User
from app.schemas.experience_schema import (
    ExperienceCreateRequest,
    ExperienceResponse,
    ExperienceUpdateRequest,
)
from app.utils.jwt_handler import get_current_user

router = APIRouter(prefix="/api/experiences", tags=["Experience"])


@router.get("", response_model=List[ExperienceResponse])
def list_experiences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[ExperienceResponse]:
    return experience_controller.handle_list_experiences(db, current_user)


@router.post("", response_model=ExperienceResponse, status_code=status.HTTP_201_CREATED)
def create_experience(
    payload: ExperienceCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExperienceResponse:
    return experience_controller.handle_create_experience(db, current_user, payload)


@router.put("/{experience_id}", response_model=ExperienceResponse)
def update_experience(
    experience_id: int,
    payload: ExperienceUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExperienceResponse:
    return experience_controller.handle_update_experience(
        db, current_user, experience_id, payload
    )


@router.delete("/{experience_id}")
def delete_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    return experience_controller.handle_delete_experience(db, current_user, experience_id)
