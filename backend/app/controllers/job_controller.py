"""Job description CRUD controller."""

from typing import List

from sqlalchemy.orm import Session

from app.models.user_model import User
from app.schemas.job_schema import JobCreateRequest, JobResponse, JobUpdateRequest
from app.services import job_service


def handle_list_jobs(db: Session, user: User) -> List[JobResponse]:
    return [job_service.job_to_response(j) for j in job_service.list_jobs(db, user.id)]


def handle_create_job(db: Session, user: User, payload: JobCreateRequest) -> JobResponse:
    return job_service.job_to_response(job_service.create_job(db, user.id, payload))


def handle_get_job(db: Session, user: User, job_id: int) -> JobResponse:
    return job_service.job_to_response(job_service.get_job_for_user(db, user.id, job_id))


def handle_update_job(db: Session, user: User, job_id: int, payload: JobUpdateRequest) -> JobResponse:
    return job_service.job_to_response(job_service.update_job(db, user.id, job_id, payload))


def handle_delete_job(db: Session, user: User, job_id: int) -> dict:
    job_service.delete_job(db, user.id, job_id)
    return {"message": "Job description deleted successfully."}
