"""Optional SentenceTransformer loader with built-in pure-Python fallback."""

import logging
from typing import Any, Optional

from app.config.settings import settings

logger = logging.getLogger(__name__)
_model: Optional[Any] = None
_checked = False
_engine = "hybrid-tfidf-taxonomy"


def load_embedding_model() -> tuple[Optional[Any], str]:
    global _model, _checked, _engine
    if _checked:
        return _model, _engine
    _checked = True
    if settings.USE_SENTENCE_TRANSFORMERS:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore

            _model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
            _engine = f"sentence-transformers:{settings.EMBEDDING_MODEL_NAME}"
        except Exception as exc:
            logger.warning("SentenceTransformer unavailable (%s); falling back to TF-IDF.", exc)
    return _model, _engine
