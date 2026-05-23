"""
embeddings.py — Shared embedding module using HuggingFace BGE model locally.

Uses BAAI/bge-base-en-v1.5 (768-dim) via sentence-transformers.
Runs entirely offline — no API keys or rate limits needed for embeddings.
"""

from sentence_transformers import SentenceTransformer

from config import settings

# Load model once (cached after first download)
_model = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model


def embed_single(text: str) -> list[float]:
    """Embed a single text string. Used for queries at retrieval time."""
    model = _get_model()
    # BGE recommends prepending "Represent this sentence:" for queries
    vector = model.encode(text, normalize_embeddings=True)
    return vector.tolist()


def embed_batch(texts: list[str], batch_size: int = 64) -> list[list[float]]:
    """
    Embed a list of texts in batches.
    Returns a list of embedding vectors (one per input text).
    """
    model = _get_model()
    vectors = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        normalize_embeddings=True,
    )
    return vectors.tolist()
