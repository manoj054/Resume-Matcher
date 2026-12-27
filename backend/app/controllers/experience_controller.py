"""Candidate professional experience CRUD controller."""

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.experience_model import Experience
from app.models.user_model import User
from app.schemas.experience_schema import ExperienceCreateRequest, ExperienceResponse, ExperienceUpdateRequest


def _get_exp(db: Session, user_id: int, exp_id: int) -> Experience:
    exp = db.query(Experience).filter(Experience.id == exp_id, Experience.user_id == user_id).first()
    if not exp:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Experience entry not found.")
    return exp


def handle_list_experiences(db: Session, user: User) -> List[ExperienceResponse]:
    rows = db.query(Experience).filter(Experience.user_id == user.id).order_by(Experience.is_current.desc(), Experience.created_at.desc()).all()
    return [ExperienceResponse.model_validate(r) for r in rows]


def handle_create_experience(db: Session, user: User, payload: ExperienceCreateRequest) -> ExperienceResponse:
    exp = Experience(
        user_id=user.id,
        job_role=payload.job_role.strip(),
        company_name=payload.company_name.strip(),
        years_of_experience=float(payload.years_of_experience),
        start_date=payload.start_date.strip() if payload.start_date else None,
        end_date=None if payload.is_current else (payload.end_date.strip() if payload.end_date else None),
        is_current=payload.is_current,
        description=payload.description.strip(),
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return ExperienceResponse.model_validate(exp)


def handle_update_experience(db: Session, user: User, exp_id: int, payload: ExperienceUpdateRequest) -> ExperienceResponse:
    exp = _get_exp(db, user.id, exp_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if isinstance(value, str):
            value = value.strip() or None if field in {"start_date", "end_date"} else value.strip()
        setattr(exp, field, value)
    if exp.is_current:
        exp.end_date = None
    db.commit()
    db.refresh(exp)
    return ExperienceResponse.model_validate(exp)


def handle_delete_experience(db: Session, user: User, exp_id: int) -> dict:
    db.delete(_get_exp(db, user.id, exp_id))
    db.commit()
    return {"message": "Experience entry deleted successfully."}
