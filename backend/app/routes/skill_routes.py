"""Candidate skills API routes."""

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers import skill_controller
from app.models.user_model import User
from app.schemas.skill_schema import SkillCreateRequest, SkillResponse, SkillUpdateRequest
from app.utils.jwt_handler import get_current_user

router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("", response_model=List[SkillResponse])
def list_skills(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> List[SkillResponse]:
    return skill_controller.handle_list_skills(db, user)


@router.post("", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
def create_skill(payload: SkillCreateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> SkillResponse:
    return skill_controller.handle_create_skill(db, user, payload)


@router.put("/{skill_id}", response_model=SkillResponse)
def update_skill(skill_id: int, payload: SkillUpdateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> SkillResponse:
    return skill_controller.handle_update_skill(db, user, skill_id, payload)


@router.delete("/{skill_id}")
def delete_skill(skill_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    return skill_controller.handle_delete_skill(db, user, skill_id)
