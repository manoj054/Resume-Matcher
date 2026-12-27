"""Candidate skills CRUD controller."""

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.skill_model import Skill
from app.models.user_model import User
from app.schemas.skill_schema import SkillCreateRequest, SkillResponse, SkillUpdateRequest
from app.services.skill_extraction_service import guess_skill_category
from app.utils.text_preprocessing import normalize_skill


def _get_skill(db: Session, user_id: int, skill_id: int) -> Skill:
    skill = db.query(Skill).filter(Skill.id == skill_id, Skill.user_id == user_id).first()
    if not skill:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Skill not found.")
    return skill


def handle_list_skills(db: Session, user: User) -> List[SkillResponse]:
    rows = db.query(Skill).filter(Skill.user_id == user.id).order_by(Skill.category.asc(), Skill.name.asc()).all()
    return [SkillResponse.model_validate(s) for s in rows]


def handle_create_skill(db: Session, user: User, payload: SkillCreateRequest) -> SkillResponse:
    name, norm = payload.name.strip(), normalize_skill(payload.name)
    if not norm:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid skill name.")
    if db.query(Skill).filter(Skill.user_id == user.id, Skill.normalized_name == norm).first():
        raise HTTPException(status.HTTP_409_CONFLICT, f"Skill '{name}' already exists.")

    cat = payload.category.strip()
    skill = Skill(
        user_id=user.id,
        name=name,
        normalized_name=norm,
        category=guess_skill_category(name) if not cat or cat == "Technical" else cat,
        proficiency=payload.proficiency.strip() or "Intermediate",
        years_used=payload.years_used,
        source="manual",
    )
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return SkillResponse.model_validate(skill)


def handle_update_skill(db: Session, user: User, skill_id: int, payload: SkillUpdateRequest) -> SkillResponse:
    skill = _get_skill(db, user.id, skill_id)
    if payload.name is not None:
        name, norm = payload.name.strip(), normalize_skill(payload.name)
        if not norm:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid skill name.")
        conflict = db.query(Skill).filter(Skill.user_id == user.id, Skill.normalized_name == norm, Skill.id != skill_id).first()
        if conflict:
            raise HTTPException(status.HTTP_409_CONFLICT, f"Skill '{name}' already exists.")
        skill.name, skill.normalized_name = name, norm
    if payload.category is not None:
        skill.category = payload.category.strip() or "Technical"
    if payload.proficiency is not None:
        skill.proficiency = payload.proficiency.strip() or "Intermediate"
    if payload.years_used is not None:
        skill.years_used = payload.years_used
    db.commit()
    db.refresh(skill)
    return SkillResponse.model_validate(skill)


def handle_delete_skill(db: Session, user: User, skill_id: int) -> dict:
    db.delete(_get_skill(db, user.id, skill_id))
    db.commit()
    return {"message": "Skill deleted successfully."}
