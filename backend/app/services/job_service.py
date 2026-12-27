"""Job Description CRUD service."""

import json
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_model import JobDescription
from app.schemas.job_schema import JobCreateRequest, JobResponse, JobUpdateRequest
from app.services.skill_extraction_service import extract_skills_from_text
from app.utils.text_preprocessing import deduplicate_skills


def job_to_response(job: JobDescription) -> JobResponse:
    return JobResponse(
        id=job.id,
        user_id=job.user_id,
        title=job.title,
        company_name=job.company_name,
        description=job.description,
        required_skills=json.loads(job.required_skills_json or "[]"),
        preferred_skills=json.loads(job.preferred_skills_json or "[]"),
        min_years_experience=job.min_years_experience,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def _resolve_required(description: str, skills: List[str]) -> List[str]:
    return deduplicate_skills(skills) or extract_skills_from_text(description)


def create_job(db: Session, user_id: int, payload: JobCreateRequest) -> JobDescription:
    job = JobDescription(
        user_id=user_id,
        title=payload.title.strip(),
        company_name=payload.company_name.strip(),
        description=payload.description.strip(),
        required_skills_json=json.dumps(_resolve_required(payload.description, payload.required_skills)),
        preferred_skills_json=json.dumps(deduplicate_skills(payload.preferred_skills)),
        min_years_experience=float(payload.min_years_experience),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session, user_id: int) -> List[JobDescription]:
    return db.query(JobDescription).filter(JobDescription.user_id == user_id).order_by(JobDescription.updated_at.desc()).all()


def get_job_for_user(db: Session, user_id: int, job_id: int) -> JobDescription:
    job = db.query(JobDescription).filter(JobDescription.id == job_id, JobDescription.user_id == user_id).first()
    if not job:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Job description not found.")
    return job


def update_job(db: Session, user_id: int, job_id: int, payload: JobUpdateRequest) -> JobDescription:
    job = get_job_for_user(db, user_id, job_id)
    if payload.title is not None:
        job.title = payload.title.strip()
    if payload.company_name is not None:
        job.company_name = payload.company_name.strip()
    if payload.description is not None:
        job.description = payload.description.strip()
    if payload.required_skills is not None:
        job.required_skills_json = json.dumps(_resolve_required(job.description, payload.required_skills))
    if payload.preferred_skills is not None:
        job.preferred_skills_json = json.dumps(deduplicate_skills(payload.preferred_skills))
    if payload.min_years_experience is not None:
        job.min_years_experience = float(payload.min_years_experience)
    db.commit()
    db.refresh(job)
    return job


def delete_job(db: Session, user_id: int, job_id: int) -> None:
    db.delete(get_job_for_user(db, user_id, job_id))
    db.commit()
