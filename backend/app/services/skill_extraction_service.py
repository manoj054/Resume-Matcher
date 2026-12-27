"""Automatic skill extraction from resume and job description text."""

import re
from typing import List

from app.utils.text_preprocessing import SKILL_SYNONYMS, deduplicate_skills, normalize_skill

SKILLS_BY_CATEGORY: dict[str, list[str]] = {
    "Programming": ["Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust", "PHP", "Ruby", "Swift", "Kotlin", "SQL", "R"],
    "Frontend": ["HTML", "CSS", "React", "Next.js", "Vue.js", "Angular", "Tailwind CSS", "Bootstrap", "Redux", "Sass"],
    "Mobile": ["React Native", "Flutter", "Android", "iOS"],
    "Backend": ["FastAPI", "Django", "Flask", "Node.js", "Express", "Spring Boot", ".NET", "GraphQL", "REST API", "Microservices", "SQLAlchemy", "gRPC"],
    "Database": ["PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis", "Oracle", "SQL Server", "DynamoDB", "Elasticsearch", "Firebase", "Supabase"],
    "Cloud": ["AWS", "Azure", "GCP"],
    "DevOps": ["Docker", "Kubernetes", "Terraform", "Jenkins", "GitHub Actions", "CI/CD", "Linux", "Nginx", "Git", "GitHub", "GitLab"],
    "AI/ML": ["Machine Learning", "Deep Learning", "Natural Language Processing", "Computer Vision", "TensorFlow", "PyTorch", "Scikit-learn"],
    "Data": ["Pandas", "NumPy", "Power BI", "Tableau", "Excel", "Apache Spark", "Airflow", "Data Analysis", "Data Visualization"],
    "Testing": ["Pytest", "Jest", "Selenium", "Cypress", "Unit Testing", "Integration Testing"],
    "Security": ["OAuth", "JWT", "Cybersecurity"],
    "Methodology": ["Agile", "Scrum", "Jira", "Project Management", "Communication", "Leadership", "Problem Solving", "Teamwork"],
}

_CANONICAL_LOOKUP = {normalize_skill(s): (s, cat) for cat, items in SKILLS_BY_CATEGORY.items() for s in items}


def _present(term: str, lowered: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(term.lower())}(?![A-Za-z0-9])", lowered) is not None


def extract_skills_from_text(text: str) -> List[str]:
    if not text:
        return []
    lowered = text.lower()
    found: List[str] = []
    for norm, (display, _cat) in _CANONICAL_LOOKUP.items():
        if display == "R":
            if re.search(r"\bR\s+(programming|language|studio|statistical)\b", text):
                found.append("R")
        elif _present(display, lowered):
            found.append(display)
    for alias, target in SKILL_SYNONYMS.items():
        if target in _CANONICAL_LOOKUP and _present(alias, lowered):
            found.append(_CANONICAL_LOOKUP[target][0])
    return deduplicate_skills(found)


def guess_skill_category(skill_name: str) -> str:
    hit = _CANONICAL_LOOKUP.get(normalize_skill(skill_name))
    return hit[1] if hit else "Technical"
