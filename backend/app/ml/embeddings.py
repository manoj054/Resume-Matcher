"""Embedding generation via SentenceTransformers or normalized TF-IDF bigram vectors."""

from collections import Counter
import math
from typing import Dict, List, Union

from app.ml.model_loader import load_embedding_model
from app.utils.text_preprocessing import generate_ngrams, tokenize

VectorType = Union[List[float], Dict[str, float]]


def compute_tfidf_vectors(texts: List[str]) -> List[Dict[str, float]]:
    if not texts:
        return []
    docs = [generate_ngrams(tokenize(t), 2) for t in texts]
    n = len(docs)
    df = Counter(term for d in docs for term in set(d))
    vectors: List[Dict[str, float]] = []
    for d in docs:
        vec = {
            t: (1.0 + math.log(c)) * (math.log((1 + n) / (1 + df[t])) + 1.0)
            for t, c in Counter(d).items()
        }
        norm = math.sqrt(sum(v * v for v in vec.values()))
        vectors.append({k: v / norm for k, v in vec.items()} if norm else vec)
    return vectors


def generate_embeddings(texts: List[str]) -> tuple[List[VectorType], str]:
    model, engine = load_embedding_model()
    if model is not None:
        return [v.tolist() for v in model.encode(texts, normalize_embeddings=True)], engine
    return compute_tfidf_vectors(texts), engine
