"""AI Resume Matching engine: Experience priority (50%), Skills (35%), Semantic similarity (15%)."""

import json
from typing import List

from sqlalchemy.orm import Session

from app.config.settings import settings
from app.ml.similarity_calculator import compute_text_similarity, evaluate_skill_alignment
from app.models.experience_model import Experience
from app.models.job_model import JobDescription
from app.models.match_result_model import MatchResult
from app.models.resume_model import Resume
from app.models.skill_model import Skill
from app.schemas.match_schema import MatchResultResponse
from app.services.skill_extraction_service import extract_skills_from_text
from app.utils.text_preprocessing import deduplicate_skills, tokenize

EXPERIENCE_WEIGHT = 0.50
SKILL_WEIGHT = 0.35
SEMANTIC_WEIGHT = 0.15


def match_to_response(m: MatchResult) -> MatchResultResponse:
    return MatchResultResponse(
        id=m.id,
        user_id=m.user_id,
        resume_id=m.resume_id,
        resume_title=m.resume.title if m.resume else "",
        job_id=m.job_id,
        job_title=m.job.title if m.job else "",
        company_name=m.job.company_name if m.job else "",
        match_score=m.match_score,
        skill_score=m.skill_score,
        experience_score=m.experience_score,
        semantic_score=m.semantic_score,
        threshold_used=m.threshold_used,
        decision=m.decision,
        matched_skills=json.loads(m.matched_skills_json or "[]"),
        missing_skills=json.loads(m.missing_skills_json or "[]"),
        partial_skills=json.loads(m.partial_skills_json or "[]"),
        experience_analysis=m.experience_analysis,
        candidate_years_experience=round(float(m.candidate_years_experience or 0.0), 2),
        required_years_experience=round(float(m.required_years_experience or 0.0), 2),
        experience_met=bool(m.experience_met),
        rejection_reason=m.rejection_reason or "",
        candidate_experiences=json.loads(m.candidate_experiences_json or "[]"),
        explanation=m.explanation,
        recommendations=json.loads(m.recommendations_json or "[]"),
        engine_used=m.engine_used,
        created_at=m.created_at,
    )


def _score_experience(years: float, req_years: float, exps: List[Experience], title: str, desc: str) -> tuple[float, bool, str]:
    exp_met = req_years <= 0 or years >= req_years
    if req_years <= 0:
        y_score = 100.0 if years > 0 else 75.0
        y_note = f"Candidate has {years:.2f} yr(s) experience (no minimum required)."
    elif exp_met:
        y_score = 100.0
        y_note = f"Meets experience requirement: {years:.2f} yr(s) vs. {req_years:.2f} yr(s) required."
    else:
        gap = round(req_years - years, 2)
        y_score = (years / req_years) * 100.0
        y_note = f"Insufficient experience — short by {gap:.2f} yr(s): candidate has {years:.2f} yr(s) vs. {req_years:.2f} yr(s) required."

    role_toks = set(tokenize(f"{title} {desc}"))
    exp_toks = set(tokenize(" ".join(f"{e.job_role} {e.company_name} {e.description}" for e in exps)))
    if not role_toks or not exp_toks:
        t_score, r_note = (70.0 if years > 0 else 30.0), "Add detailed roles to strengthen alignment."
    else:
        jt = set(tokenize(title))
        er = set(tokenize(" ".join(e.job_role for e in exps)))
        t_overlap = len(jt & er) / len(jt) if jt else 0.5
        d_overlap = len(role_toks & exp_toks) / min(len(role_toks), 20)
        t_score = min(100.0, (0.6 * t_overlap + 0.4 * min(1.0, d_overlap)) * 100.0)
        r_note = f"Previous roles {'align well' if t_overlap >= 0.5 else 'partially align'} with '{title}'."

    return round(min(100.0, max(0.0, 0.75 * y_score + 0.25 * t_score)), 2), exp_met, f"{y_note} {r_note}"


def run_resume_match(db: Session, user_id: int, resume: Resume, job: JobDescription) -> MatchResult:
    user_skills = [s.name for s in db.query(Skill).filter(Skill.user_id == user_id).all()]
    experiences = db.query(Experience).filter(Experience.user_id == user_id).order_by(Experience.is_current.desc(), Experience.created_at.desc()).all()
    cand_skills = deduplicate_skills(user_skills + json.loads(resume.extracted_skills_json or "[]"))

    logged_years = sum(float(e.years_of_experience or 0.0) for e in experiences)
    parsed_years = float(resume.extracted_years_experience or 0.0)
    years = round(max(logged_years, parsed_years), 2)
    req_years = round(float(job.min_years_experience or 0.0), 2)

    req_skills = json.loads(job.required_skills_json or "[]") or extract_skills_from_text(job.description)
    pref_skills = json.loads(job.preferred_skills_json or "[]")

    exp_snapshots = [
        {
            "job_role": e.job_role,
            "company_name": e.company_name,
            "years_of_experience": round(float(e.years_of_experience or 0.0), 2),
            "is_current": bool(e.is_current),
        }
        for e in experiences
    ]

    exp_text = "\n".join(f"{e.job_role} at {e.company_name} ({e.years_of_experience}y): {e.description}" for e in experiences)
    cand_text = f"Skills: {', '.join(cand_skills)}\nExperience:\n{exp_text}\nResume:\n{resume.parsed_text or ''}"
    job_text = f"Title: {job.title}\nCompany: {job.company_name}\nRequired: {', '.join(req_skills)}\nPreferred: {', '.join(pref_skills)}\nMin Years: {req_years}\n{job.description}"

    sk = evaluate_skill_alignment(req_skills, cand_skills, cand_text)
    exp_score, exp_met, exp_note = _score_experience(years, req_years, experiences, job.title, job.description)
    sem_score, engine = compute_text_similarity(cand_text, job_text)

    overall = round(min(100.0, max(0.0, EXPERIENCE_WEIGHT * exp_score + SKILL_WEIGHT * sk["score"] + SEMANTIC_WEIGHT * sem_score)), 2)
    threshold = settings.MATCH_ACCEPTANCE_THRESHOLD
    matched, partial, missing = sk["matched"], sk["partial"], sk["missing"]

    # Hard experience gate: even if overall score >= 75%, insufficient experience triggers REJECTED
    rejection_reason = ""
    if not exp_met:
        decision = "REJECTED"
        gap = round(req_years - years, 2)
        rejection_reason = (
            f"Rejected due to insufficient experience: {years:.2f} yr(s) provided, "
            f"but {req_years:.2f} yr(s) required (short by {gap:.2f} yr(s)). "
            "Experience is mandatory even when skills match above 75%."
        )
    elif overall >= threshold:
        decision = "ACCEPTED"
    else:
        decision = "REJECTED"
        rejection_reason = f"Overall match score ({overall:.1f}%) is below the {threshold:.0f}% acceptance threshold."

    explanation = (
        f"Overall match score is {overall:.1f}% (threshold: {threshold:.0f}%) — {decision}. "
        f"Experience (main priority, 50%): {exp_score:.1f}% ({years:.2f} / {req_years:.2f} yrs). "
        f"Skills (35%): {len(matched)}/{len(matched) + len(partial) + len(missing)} matched ({sk['score']:.1f}%). "
        f"Semantic similarity (15%): {sem_score:.1f}%."
        + (f" Missing skills: {', '.join(missing)}." if missing else "")
        + (f" Related: {', '.join(partial)}." if partial else "")
    )
    if not exp_met:
        explanation = f"{rejection_reason} {explanation}"

    recs: List[str] = []
    if not exp_met:
        recs.append(f"Gain or log {req_years - years:.2f} more year(s) of relevant experience (decimal values like 0.5, 1.2, 2.5 are supported).")
    if missing:
        recs.append(f"Highlight or build the missing required skills: {', '.join(missing[:6])}.")
    if partial:
        recs.append(f"Explicitly list hands-on experience with related skills: {', '.join(partial[:4])}.")
    if sem_score < 60.0:
        recs.append("Tailor your resume summary and bullets closer to the job description phrasing.")
    if decision == "ACCEPTED" and not recs:
        recs.append("Strong fit across experience and skills! Prepare concrete examples for interviews.")

    result = MatchResult(
        user_id=user_id,
        resume_id=resume.id,
        job_id=job.id,
        match_score=overall,
        skill_score=sk["score"],
        experience_score=exp_score,
        semantic_score=sem_score,
        threshold_used=threshold,
        decision=decision,
        matched_skills_json=json.dumps(matched),
        missing_skills_json=json.dumps(missing),
        partial_skills_json=json.dumps(partial),
        experience_analysis=exp_note,
        candidate_years_experience=years,
        required_years_experience=req_years,
        experience_met=exp_met,
        rejection_reason=rejection_reason,
        candidate_experiences_json=json.dumps(exp_snapshots),
        explanation=explanation,
        recommendations_json=json.dumps(recs),
        engine_used=engine,
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result
