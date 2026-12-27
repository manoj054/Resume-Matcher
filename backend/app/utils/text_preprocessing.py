"""Text normalization, tokenization, and skill canonicalization helpers."""

import re
from typing import List

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "by", "can", "for", "from",
    "has", "have", "in", "into", "is", "it", "of", "on", "or", "our", "should",
    "that", "the", "their", "this", "to", "use", "using", "used", "we", "will",
    "with", "you", "your", "also", "able", "all", "any", "both", "but", "good",
    "including", "job", "looking", "more", "must", "need", "new", "not", "plus",
    "preferred", "required", "requirements", "responsibilities", "role", "skills",
    "strong", "team", "work", "working", "years", "year", "experience", "knowledge",
}

SKILL_SYNONYMS: dict[str, str] = {
    "js": "javascript", "es6": "javascript", "ts": "typescript",
    "node": "node.js", "nodejs": "node.js", "py": "python", "python3": "python",
    "reactjs": "react", "react.js": "react", "vuejs": "vue.js", "vue": "vue.js",
    "nextjs": "next.js", "next": "next.js", "expressjs": "express", "express.js": "express",
    "postgres": "postgresql", "psql": "postgresql", "mongo": "mongodb",
    "k8s": "kubernetes", "amazon web services": "aws",
    "google cloud": "gcp", "google cloud platform": "gcp", "microsoft azure": "azure",
    "ml": "machine learning", "dl": "deep learning", "nlp": "natural language processing",
    "sklearn": "scikit-learn", "scikit learn": "scikit-learn", "tf": "tensorflow",
    "rest": "rest api", "restful": "rest api", "rest apis": "rest api", "restful api": "rest api",
    "cicd": "ci/cd", "continuous integration": "ci/cd", "continuous delivery": "ci/cd",
    "html5": "html", "css3": "css", "tailwind": "tailwind css", "tailwindcss": "tailwind css",
    "scrum": "agile", "dotnet": ".net", "csharp": "c#", "cpp": "c++",
    "golang": "go", "powerbi": "power bi",
}


def normalize_skill(skill: str) -> str:
    cleaned = re.sub(r"[^a-z0-9+#./\-\s]", " ", (skill or "").lower())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .-/")
    return SKILL_SYNONYMS.get(cleaned, cleaned)


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    cleaned = re.sub(r"[^a-z0-9+#./\-\s]", " ", (text or "").lower().replace("\u2013", "-"))
    out: List[str] = []
    for raw in re.findall(r"[a-z0-9][a-z0-9+#./\-]*", cleaned):
        tok = raw.strip(".-/")
        if not tok or (len(tok) == 1 and tok not in {"c", "r"}):
            continue
        if remove_stopwords and tok in STOPWORDS:
            continue
        out.append(SKILL_SYNONYMS.get(tok, tok))
    return out


def generate_ngrams(tokens: List[str], n: int = 2) -> List[str]:
    return tokens + [" ".join(tokens[i : i + k]) for k in range(2, n + 1) for i in range(len(tokens) - k + 1)]


def deduplicate_skills(skills: List[str]) -> List[str]:
    seen, out = set(), []
    for s in skills:
        label = (s or "").strip()
        norm = normalize_skill(label)
        if label and norm and norm not in seen:
            seen.add(norm)
            out.append(label)
    return out
