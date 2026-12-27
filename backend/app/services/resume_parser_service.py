"""PDF and DOCX resume text extraction service."""

from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import HTTPException, status
from pypdf import PdfReader


def parse_resume_bytes(content: bytes, file_type: str) -> str:
    kind = file_type.lower().lstrip(".")
    try:
        if kind == "pdf":
            reader = PdfReader(BytesIO(content))
            return "\n\n".join(t for p in reader.pages if (t := (p.extract_text() or "").strip()))
        if kind == "docx":
            doc = Document(BytesIO(content))
            lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            lines += [" | ".join(c.text.strip() for c in r.cells if c.text.strip()) for t in doc.tables for r in t.rows]
            return "\n".join(l for l in lines if l).strip()
    except Exception as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Failed to parse {kind.upper()} resume: {exc}") from exc
    raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only PDF and DOCX formats are supported.")


def save_resume_file(target_path: Path, content: bytes) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(content)
