"""
Embedding generation using local BGE model via sentence-transformers.

BGE (BAAI General Embedding) is well-suited for legal/domain text retrieval.
The model is cached locally after first download — no API cost, no network after first run.

Usage:
    from ingestion.embed import get_embedder, embed_texts
    embedder = get_embedder()
    vectors = embed_texts(embedder, ["text1", "text2"])
"""
from __future__ import annotations

import sys
from pathlib import Path
from functools import lru_cache

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


@lru_cache(maxsize=1)
def get_embedder():
    """Load the BGE model (cached after first call)."""
    from sentence_transformers import SentenceTransformer
    print(f"[embed] Loading model: {settings.embedding_model} ...")
    model = SentenceTransformer(
        settings.embedding_model,
        device=settings.embedding_device,
    )
    print(f"[embed] Model loaded. Embedding dim: {model.get_sentence_embedding_dimension()}")
    return model


def embed_texts(
    model,
    texts: list[str],
    batch_size: int = 64,
    show_progress: bool = True,
) -> list[list[float]]:
    """
    Embed a list of texts, returning a list of float vectors.

    For BGE models, adding the instruction prefix improves retrieval quality:
    - For indexing (documents): no prefix needed
    - For querying (search queries): prepend "Represent this sentence for searching relevant passages: "
    """
    if not texts:
        return []

    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=show_progress,
        normalize_embeddings=True,   # cosine similarity ready
        convert_to_numpy=True,
    )
    return embeddings.tolist()


def embed_query(model, query: str) -> list[float]:
    """
    Embed a single search query.
    BGE uses an instruction prefix for queries to improve retrieval quality.
    """
    instruction = "Represent this sentence for searching relevant passages: "
    prefixed = instruction + query
    embedding = model.encode(
        prefixed,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return embedding.tolist()
