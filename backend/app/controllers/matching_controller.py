"""AI Resume Matching and dashboard analytics controller."""

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.experience_model import Experience
from app.models.job_model import JobDescription
from app.models.match_result_model import MatchResult
from app.models.resume_model import Resume
from app.models.skill_model import Skill
from app.models.user_model import User
from app.schemas.job_schema import JobCreateRequest
from app.schemas.match_schema import DashboardStatsResponse, MatchRequest, MatchResultResponse, QuickMatchRequest
from app.services import ai_matching_service, job_service


def _get_match(db: Session, user_id: int, match_id: int) -> MatchResult:
    match = db.query(MatchResult).filter(MatchResult.id == match_id, MatchResult.user_id == user_id).first()
    if not match:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Match result not found.")
    return match


def handle_run_match(db: Session, user: User, payload: MatchRequest) -> MatchResultResponse:
    resume = db.query(Resume).filter(Resume.id == payload.resume_id, Resume.user_id == user.id).first()
    if not resume:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found.")
    job = job_service.get_job_for_user(db, user.id, payload.job_id)
    return ai_matching_service.match_to_response(ai_matching_service.run_resume_match(db, user.id, resume, job))


def handle_quick_match(db: Session, user: User, payload: QuickMatchRequest) -> MatchResultResponse:
    q = db.query(Resume).filter(Resume.user_id == user.id)
    resume = q.filter(Resume.id == payload.resume_id).first() if payload.resume_id else q.order_by(Resume.is_primary.desc(), Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Please upload a resume before running AI matching.")

    job = job_service.create_job(
        db,
        user.id,
        JobCreateRequest(
            title=payload.job_title,
            company_name=payload.company_name,
            description=payload.job_description,
            required_skills=payload.required_skills,
            preferred_skills=payload.preferred_skills,
            min_years_experience=payload.min_years_experience,
        ),
    )
    return ai_matching_service.match_to_response(ai_matching_service.run_resume_match(db, user.id, resume, job))


def handle_list_matches(db: Session, user: User) -> List[MatchResultResponse]:
    rows = db.query(MatchResult).filter(MatchResult.user_id == user.id).order_by(MatchResult.created_at.desc()).all()
    return [ai_matching_service.match_to_response(m) for m in rows]


def handle_delete_match(db: Session, user: User, match_id: int) -> dict:
    db.delete(_get_match(db, user.id, match_id))
    db.commit()
    return {"message": "Match result deleted successfully."}


def handle_dashboard_stats(db: Session, user: User) -> DashboardStatsResponse:
    exps = db.query(Experience).filter(Experience.user_id == user.id).all()
    matches = db.query(MatchResult).filter(MatchResult.user_id == user.id).order_by(MatchResult.created_at.desc()).all()
    accepted = sum(1 for m in matches if m.decision == "ACCEPTED")
    return DashboardStatsResponse(
        total_resumes=db.query(Resume).filter(Resume.user_id == user.id).count(),
        total_skills=db.query(Skill).filter(Skill.user_id == user.id).count(),
        total_experiences=len(exps),
        total_years_experience=round(sum(float(e.years_of_experience or 0) for e in exps), 2),
        total_jobs=db.query(JobDescription).filter(JobDescription.user_id == user.id).count(),
        total_matches=len(matches),
        accepted_count=accepted,
        rejected_count=len(matches) - accepted,
        average_score=round(sum(m.match_score for m in matches) / len(matches), 1) if matches else 0.0,
        best_score=round(max((m.match_score for m in matches), default=0.0), 1),
        acceptance_threshold=settings.MATCH_ACCEPTANCE_THRESHOLD,
        recent_matches=[ai_matching_service.match_to_response(m) for m in matches[:5]],
    )
