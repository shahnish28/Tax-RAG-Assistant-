"""
Retrieval facade — the single entry point the orchestrator calls.

Flow:
  1. Decompose the query into sub-queries (if compound)
  2. For each sub-query: build a metadata filter, run hybrid search
  3. Merge and dedupe results across sub-queries
  4. Rerank the merged candidate pool
  5. Return top_k RetrievedChunks

Public API
----------
retrieve(query, regime_hint, assessment_year, top_k, use_decomposition, use_rerank)
    -> RetrievalResult
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import RetrievedChunk
from retrieval.hybrid_search import HybridSearcher
from retrieval.metadata_filter import build_where_filter
from retrieval.query_rewriter import decompose
from retrieval.reranker import rerank


@dataclass
class RetrievalResult:
    query: str
    sub_queries: list[str]
    chunks: list[RetrievedChunk]
    metadata_filter_applied: bool = False
    where_filter: dict | None = None


@lru_cache(maxsize=1)
def _get_searcher() -> HybridSearcher:
    """Cache the searcher so Chroma/BM25/BGE load only once per process."""
    return HybridSearcher()


def retrieve(
    query: str,
    *,
    regime_hint: str | None = None,
    assessment_year: str | None = None,
    top_k: int | None = None,
    use_decomposition: bool = True,
    use_rerank: bool = True,
) -> RetrievalResult:
    """
    Retrieve the most relevant chunks for a query.

    Parameters
    ----------
    query : str
    regime_hint : 'old' | 'new' | None
        Explicit regime filter; overrides regime detected in the query text.
    assessment_year : str | None
        Explicit AY filter (e.g. 'AY2025-26').
    top_k : int
        Number of chunks to return (default settings.top_k_rerank).
    use_decomposition : bool
        Whether to decompose compound queries.
    use_rerank : bool
        Whether to apply the LLM reranker.
    """
    top_k = top_k or settings.top_k_rerank
    searcher = _get_searcher()

    # 1. Decompose
    sub_queries = decompose(query) if use_decomposition else [query]

    # 2 + 3. Retrieve per sub-query and merge (dedupe by chunk_id, keep best score)
    merged: dict[str, RetrievedChunk] = {}
    any_filter = False
    last_where: dict | None = None

    for sq in sub_queries:
        where = build_where_filter(sq, regime_hint, assessment_year)
        if where is not None:
            any_filter = True
            last_where = where

        # Retrieve a wider pool per sub-query so the reranker has candidates
        pool_k = max(top_k, settings.top_k_dense)
        hits = searcher.search(sq, top_k=pool_k, metadata_where=where)

        for h in hits:
            existing = merged.get(h.chunk_id)
            if existing is None or h.score > existing.score:
                merged[h.chunk_id] = h

    candidates = sorted(merged.values(), key=lambda c: c.score, reverse=True)

    # 4. Rerank the merged pool against the ORIGINAL query
    if use_rerank:
        final = rerank(query, candidates, top_k=top_k)
    else:
        final = candidates[:top_k]

    return RetrievalResult(
        query=query,
        sub_queries=sub_queries,
        chunks=final,
        metadata_filter_applied=any_filter,
        where_filter=last_where,
    )
