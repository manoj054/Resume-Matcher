"""Resume upload, parsing, listing, update, and deletion controller."""

import json
from pathlib import Path
from typing import List

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.resume_model import Resume
from app.models.skill_model import Skill
from app.models.user_model import User
from app.schemas.resume_schema import ResumeDetailResponse, ResumeResponse, ResumeUpdateRequest
from app.services.experience_extraction_service import extract_years_experience
from app.services.resume_parser_service import parse_resume_bytes, save_resume_file
from app.services.skill_extraction_service import extract_skills_from_text, guess_skill_category
from app.utils.file_validator import validate_and_read_resume_upload
from app.utils.text_preprocessing import normalize_skill


def _to_response(r: Resume) -> ResumeResponse:
    text = r.parsed_text or ""
    return ResumeResponse(
        id=r.id,
        user_id=r.user_id,
        title=r.title,
        original_filename=r.original_filename,
        file_type=r.file_type,
        file_size_bytes=r.file_size_bytes,
        extracted_skills=json.loads(r.extracted_skills_json or "[]"),
        extracted_years_experience=r.extracted_years_experience,
        parsed_text_preview=text[:300] + ("..." if len(text) > 300 else ""),
        is_primary=r.is_primary,
        uploaded_at=r.uploaded_at,
        updated_at=r.updated_at,
    )


def _get_resume(db: Session, user_id: int, resume_id: int) -> Resume:
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user_id).first()
    if not resume:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found.")
    return resume


async def handle_upload_resume(db: Session, user: User, file: UploadFile, title: str | None = None, auto_add_skills: bool = True) -> ResumeDetailResponse:
    content = await file.read()
    original_name, file_type, stored_name = validate_and_read_resume_upload(file, content)
    parsed_text = parse_resume_bytes(content, file_type)
    extracted_skills = extract_skills_from_text(parsed_text)
    target_path = settings.UPLOAD_DIR / stored_name
    save_resume_file(target_path, content)

    resume = Resume(
        user_id=user.id,
        title=((title or "").strip() or Path(original_name).stem.replace("_", " ").title())[:180],
        original_filename=original_name,
        stored_filename=stored_name,
        file_path=str(target_path),
        file_type=file_type,
        file_size_bytes=len(content),
        parsed_text=parsed_text,
        extracted_skills_json=json.dumps(extracted_skills),
        extracted_years_experience=extract_years_experience(parsed_text),
        is_primary=db.query(Resume).filter(Resume.user_id == user.id).count() == 0,
    )
    db.add(resume)

    if auto_add_skills and extracted_skills:
        existing = {row[0] for row in db.query(Skill.normalized_name).filter(Skill.user_id == user.id).all()}
        for name in extracted_skills:
            norm = normalize_skill(name)
            if norm and norm not in existing:
                db.add(Skill(user_id=user.id, name=name, normalized_name=norm, category=guess_skill_category(name), source="resume"))
                existing.add(norm)

    db.commit()
    db.refresh(resume)
    return ResumeDetailResponse(**_to_response(resume).model_dump(), parsed_text=parsed_text)


def handle_list_resumes(db: Session, user: User) -> List[ResumeResponse]:
    rows = db.query(Resume).filter(Resume.user_id == user.id).order_by(Resume.is_primary.desc(), Resume.uploaded_at.desc()).all()
    return [_to_response(r) for r in rows]


def handle_get_resume(db: Session, user: User, resume_id: int) -> ResumeDetailResponse:
    r = _get_resume(db, user.id, resume_id)
    return ResumeDetailResponse(**_to_response(r).model_dump(), parsed_text=r.parsed_text or "")


def handle_update_resume(db: Session, user: User, resume_id: int, payload: ResumeUpdateRequest) -> ResumeResponse:
    r = _get_resume(db, user.id, resume_id)
    if payload.title and payload.title.strip():
        r.title = payload.title.strip()[:180]
    if payload.is_primary:
        db.query(Resume).filter(Resume.user_id == user.id).update({"is_primary": False})
        r.is_primary = True
    db.commit()
    db.refresh(r)
    return _to_response(r)


def handle_delete_resume(db: Session, user: User, resume_id: int) -> dict:
    r = _get_resume(db, user.id, resume_id)
    path, was_primary = Path(r.file_path), r.is_primary
    db.delete(r)
    db.commit()
    if path.exists():
        path.unlink(missing_ok=True)
    if was_primary:
        nxt = db.query(Resume).filter(Resume.user_id == user.id).order_by(Resume.uploaded_at.desc()).first()
        if nxt:
            nxt.is_primary = True
            db.commit()
    return {"message": "Resume deleted successfully."}
