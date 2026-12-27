"""Tests for AI Resume Matching score calculation and 75% ACCEPTED/REJECTED threshold."""

from io import BytesIO

from docx import Document


def _make_resume(text: str) -> bytes:
    doc = Document()
    doc.add_paragraph(text)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_matching_accepts_above_75_and_rejects_below_75(client, verified_user_headers):
    # Upload strong Python backend resume
    resume_bytes = _make_resume(
        "Senior Python Backend Engineer with 5 years of experience building scalable REST API "
        "microservices using Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, Redis, Git, and Pytest."
    )
    resume_res = client.post(
        "/api/resumes/upload",
        headers=verified_user_headers,
        files={
            "file": (
                "senior_python.docx",
                resume_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"title": "Senior Python Resume"},
    )
    assert resume_res.status_code == 201
    resume_id = resume_res.json()["id"]

    # Add matching experience
    client.post(
        "/api/experiences",
        headers=verified_user_headers,
        json={
            "job_role": "Senior Python Backend Engineer",
            "company_name": "CloudNova",
            "years_of_experience": 5.0,
            "is_current": True,
            "description": "Designed FastAPI microservices on AWS with PostgreSQL, Docker, and Kubernetes.",
        },
    )

    # Strong match job -> should be ACCEPTED (>= 75%)
    good_match = client.post(
        "/api/matching/quick-analyze",
        headers=verified_user_headers,
        json={
            "resume_id": resume_id,
            "job_title": "Senior Python Backend Engineer",
            "company_name": "TechCorp",
            "job_description": (
                "We need a Senior Python Backend Engineer experienced with FastAPI, PostgreSQL, "
                "Docker, Kubernetes, AWS, and REST API development to build scalable microservices."
            ),
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "AWS", "REST API"],
            "min_years_experience": 4.0,
        },
    )
    assert good_match.status_code == 201, good_match.text
    good_data = good_match.json()
    assert good_data["match_score"] >= 75.0
    assert good_data["decision"] == "ACCEPTED"
    assert "Python" in good_data["matched_skills"]
    assert len(good_data["missing_skills"]) == 0

    # Weak match job (completely different domain) -> should be REJECTED (< 75%)
    bad_match = client.post(
        "/api/matching/quick-analyze",
        headers=verified_user_headers,
        json={
            "resume_id": resume_id,
            "job_title": "iOS Mobile Game Developer",
            "company_name": "PlayStudio",
            "job_description": (
                "Looking for an experienced iOS developer skilled in Swift, Objective-C, "
                "Metal, Unity, C#, 3D shaders, and mobile game monetization."
            ),
            "required_skills": ["Swift", "iOS", "Unity", "C#", "Android", "Flutter"],
            "min_years_experience": 7.0,
        },
    )
    assert bad_match.status_code == 201, bad_match.text
    bad_data = bad_match.json()
    assert bad_data["match_score"] < 75.0
    assert bad_data["decision"] == "REJECTED"
    assert "Swift" in bad_data["missing_skills"]
    assert len(bad_data["recommendations"]) > 0

    # Dashboard aggregates both results
    stats = client.get("/api/matching/dashboard", headers=verified_user_headers)
    assert stats.status_code == 200
    s = stats.json()
    assert s["total_matches"] == 2
    assert s["accepted_count"] == 1
    assert s["rejected_count"] == 1
    assert s["acceptance_threshold"] == 75.0


def test_experience_hard_gate_rejects_even_with_perfect_skills_and_decimals(client, verified_user_headers):
    resume_bytes = _make_resume(
        "Python Developer skilled in Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, REST API."
    )
    resume_res = client.post(
        "/api/resumes/upload",
        headers=verified_user_headers,
        files={
            "file": (
                "perfect_skills.docx",
                resume_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"title": "Decimal Exp Resume"},
    )
    assert resume_res.status_code == 201
    resume_id = resume_res.json()["id"]

    # Add decimal experience (2.75 years total across 2 roles)
    client.post(
        "/api/experiences",
        headers=verified_user_headers,
        json={
            "job_role": "Backend Developer",
            "company_name": "AlphaSoft",
            "years_of_experience": 1.5,
            "is_current": False,
            "description": "Python FastAPI APIs",
        },
    )
    client.post(
        "/api/experiences",
        headers=verified_user_headers,
        json={
            "job_role": "Senior Backend Developer",
            "company_name": "BetaCloud",
            "years_of_experience": 1.25,
            "is_current": True,
            "description": "Kubernetes AWS Docker PostgreSQL",
        },
    )

    # All skills match 100%, score may be >= 75%, yet required experience is 3.0 yrs > 2.75 yrs!
    res = client.post(
        "/api/matching/quick-analyze",
        headers=verified_user_headers,
        json={
            "resume_id": resume_id,
            "job_title": "Backend Developer",
            "company_name": "MegaCorp",
            "job_description": "Need Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, REST API backend developer.",
            "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "AWS", "REST API"],
            "min_years_experience": 3.0,
        },
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["match_score"] >= 75.0
    assert body["experience_met"] is False
    assert body["decision"] == "REJECTED"
    assert "insufficient experience" in body["rejection_reason"].lower()
    assert body["candidate_years_experience"] == 2.75
    assert body["required_years_experience"] == 3.0
    assert len(body["candidate_experiences"]) == 2
