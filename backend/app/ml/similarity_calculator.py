"""Cosine similarity and skill-taxonomy alignment scoring."""

import math
from typing import Iterable, List, Set

from app.ml.embeddings import VectorType, generate_embeddings
from app.utils.text_preprocessing import normalize_skill, tokenize

SKILL_CLUSTERS: List[Set[str]] = [
    {"python", "django", "fastapi", "flask", "sqlalchemy", "pandas", "numpy"},
    {"javascript", "typescript", "react", "next.js", "vue.js", "angular", "node.js", "express"},
    {"html", "css", "tailwind css", "bootstrap", "sass"},
    {"sql", "postgresql", "mysql", "sqlite", "oracle", "sql server"},
    {"mongodb", "nosql", "redis", "dynamodb", "elasticsearch"},
    {"aws", "azure", "gcp", "terraform"},
    {"docker", "kubernetes", "ci/cd", "jenkins", "github actions", "linux"},
    {"machine learning", "deep learning", "scikit-learn", "tensorflow", "pytorch", "natural language processing"},
    {"rest api", "graphql", "microservices", "grpc"},
    {"git", "github", "gitlab"},
    {"pytest", "jest", "unit testing", "integration testing", "selenium", "cypress"},
    {"java", "spring boot", "kotlin"},
    {"c++", "c", "c#", ".net", "rust", "go"},
    {"power bi", "tableau", "excel", "data analysis", "data visualization"},
]


def cosine_similarity(a: VectorType, b: VectorType) -> float:
    if isinstance(a, dict) and isinstance(b, dict):
        dot = sum(a[k] * b[k] for k in a.keys() & b.keys())
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
    else:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb))) if na and nb else 0.0


def compute_text_similarity(candidate_text: str, job_text: str) -> tuple[float, str]:
    if not candidate_text.strip() or not job_text.strip():
        return 0.0, "hybrid-tfidf-taxonomy"
    vectors, engine = generate_embeddings([candidate_text, job_text])
    raw = cosine_similarity(vectors[0], vectors[1])
    if engine == "hybrid-tfidf-taxonomy":
        ct, jt = set(tokenize(candidate_text)), set(tokenize(job_text))
        recall = len(ct & jt) / len(jt) if jt else 0.0
        score = (0.55 * min(1.0, raw * 1.45) + 0.45 * recall) * 100.0
    else:
        score = raw * 100.0
    return round(min(100.0, max(0.0, score)), 2), engine


def _is_related(req: str, cand_norms: Set[str]) -> bool:
    req_tokens = set(req.split())
    return any(
        req in c or c in req or bool(req_tokens & set(c.split())) for c in cand_norms
    ) or any(req in cl and bool(cl & cand_norms) for cl in SKILL_CLUSTERS)


def evaluate_skill_alignment(required_skills: Iterable[str], candidate_skills: Iterable[str], candidate_text: str = "") -> dict:
    cand_norms = {n for s in candidate_skills if (n := normalize_skill(s))}
    text_lower = (candidate_text or "").lower()
    text_tokens = set(tokenize(text_lower))

    reqs, seen = [], set()
    for s in required_skills:
        disp, norm = (s or "").strip(), normalize_skill(s)
        if disp and norm and norm not in seen:
            seen.add(norm)
            reqs.append((disp, norm))

    if not reqs:
        return {"score": 100.0 if cand_norms else 0.0, "matched": [], "partial": [], "missing": []}

    matched, partial, missing = [], [], []
    for disp, norm in reqs:
        in_text = (norm in text_lower) if len(norm) >= 3 else (norm in text_tokens)
        if norm in cand_norms or in_text:
            matched.append(disp)
        elif _is_related(norm, cand_norms):
            partial.append(disp)
        else:
            missing.append(disp)

    score = ((len(matched) + 0.4 * len(partial)) / len(reqs)) * 100.0
    return {"score": round(min(100.0, max(0.0, score)), 2), "matched": matched, "partial": partial, "missing": missing}
