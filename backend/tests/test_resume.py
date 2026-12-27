"""Tests for PDF/DOCX resume upload, skill management, and experience management."""

from io import BytesIO

from docx import Document


def _build_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def test_upload_docx_resume_and_extract_skills(client, verified_user_headers):
    docx_bytes = _build_docx_bytes(
        "Priya Sharma\n"
        "Senior Backend Engineer with 4 years of experience\n"
        "Skills: Python, FastAPI, PostgreSQL, Docker, REST API, Git"
    )
    res = client.post(
        "/api/resumes/upload",
        headers=verified_user_headers,
        files={
            "file": (
                "priya_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"title": "Backend Engineer Resume", "auto_add_skills": "true"},
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["file_type"] == "docx"
    assert body["extracted_years_experience"] == 4.0
    assert "Python" in body["extracted_skills"]
    assert "FastAPI" in body["extracted_skills"]
    assert "PostgreSQL" in body["extracted_skills"]

    skills_res = client.get("/api/skills", headers=verified_user_headers)
    assert skills_res.status_code == 200
    names = {s["name"] for s in skills_res.json()}
    assert {"Python", "FastAPI", "Docker"}.issubset(names)


def test_rejects_unsupported_file_type(client, verified_user_headers):
    res = client.post(
        "/api/resumes/upload",
        headers=verified_user_headers,
        files={"file": ("malware.exe", b"MZfake", "application/octet-stream")},
    )
    assert res.status_code == 400


def test_skills_and_experience_crud(client, verified_user_headers):
    # Create, update, delete skill
    skill = client.post(
        "/api/skills",
        headers=verified_user_headers,
        json={"name": "Kubernetes", "proficiency": "Advanced", "years_used": 2.5},
    )
    assert skill.status_code == 201
    skill_id = skill.json()["id"]

    upd = client.put(
        f"/api/skills/{skill_id}",
        headers=verified_user_headers,
        json={"proficiency": "Expert"},
    )
    assert upd.status_code == 200
    assert upd.json()["proficiency"] == "Expert"

    # Create experience
    exp = client.post(
        "/api/experiences",
        headers=verified_user_headers,
        json={
            "job_role": "Backend Software Engineer",
            "company_name": "Acme Cloud",
            "years_of_experience": 3.5,
            "is_current": True,
            "description": "Built FastAPI microservices with PostgreSQL and Docker.",
        },
    )
    assert exp.status_code == 201
    assert exp.json()["company_name"] == "Acme Cloud"

    deleted = client.delete(f"/api/skills/{skill_id}", headers=verified_user_headers)
    assert deleted.status_code == 200
