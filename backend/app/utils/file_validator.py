"""Validation helpers for PDF and DOCX resume uploads."""

from pathlib import Path
import re
import uuid

from fastapi import HTTPException, UploadFile, status

from app.config.settings import settings

_MAGIC = {".pdf": (b"%PDF-", "pdf"), ".docx": (b"PK\x03\x04", "docx")}
_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",
}


def validate_and_read_resume_upload(file: UploadFile, content: bytes) -> tuple[str, str, str]:
    base = Path(file.filename or "resume").name
    original = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._") or "resume"
    ext = Path(original).suffix.lower()

    if ext not in _MAGIC:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only PDF (.pdf) and DOCX (.docx) files are allowed.")
    if not content:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Uploaded file is empty.")
    if len(content) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit.")
    if file.content_type and file.content_type.lower() not in _CONTENT_TYPES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unsupported content type: {file.content_type}.")

    magic, file_type = _MAGIC[ext]
    if not content.startswith(magic):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid {file_type.upper()} file header.")

    return original, file_type, f"{uuid.uuid4().hex}{ext}"
