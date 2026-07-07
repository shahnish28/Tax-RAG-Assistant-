"""
Hybrid search: dense (BGE via ChromaDB) + sparse (BM25) merged with
Reciprocal Rank Fusion (RRF).

Why RRF over score normalisation:
- Dense cosine scores and BM25 scores live on incompatible scales
- RRF only uses ranks, so it's robust to scale differences
- Standard constant k=60 (from the original RRF paper)

Public API
----------
HybridSearcher — loads Chroma + BM25 once, reusable across queries
    .search(query, top_k, metadata_where) -> list[RetrievedChunk]
"""
from __future__ import annotations

import heapq
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import RetrievedChunk


class HybridSearcher:
    """Loads the ChromaDB collection and BM25 index once; reusable across queries."""

    def __init__(self) -> None:
        self._collection = None
        self._bm25 = None
        self._bm25_chunk_ids: list[str] = []
        self._bm25_texts: list[str] = []
        self._bm25_metas: list[dict] = []
        self._embedder = None
        self._load()

    def _load(self) -> None:
        import chromadb

        # Chroma
        client = chromadb.PersistentClient(path=str(settings.chroma_persist_dir))
        self._collection = client.get_collection(settings.chroma_collection_name)

        # BM25
        if not settings.bm25_index_path.exists():
            raise FileNotFoundError(
                f"BM25 index missing at {settings.bm25_index_path}. "
                "Run: python -m ingestion.build_index"
            )
        with settings.bm25_index_path.open("rb") as fh:
            data = pickle.load(fh)
        self._bm25 = data["bm25"]
        self._bm25_chunk_ids = data["chunk_ids"]
        self._bm25_texts = data["chunk_texts"]
        self._bm25_metas = data["chunk_metadata"]

    def _get_embedder(self):
        if self._embedder is None:
            from ingestion.embed import get_embedder
            self._embedder = get_embedder()
        return self._embedder

    # ── Dense ────────────────────────────────────────────────────────────────
    def _dense_ranks(
        self, query: str, top_k: int, where: dict | None
    ) -> dict[str, tuple[int, dict, str]]:
        """Return {chunk_id: (rank, metadata, document_text)} from dense search."""
        from ingestion.embed import embed_query

        model = self._get_embedder()
        q_emb = embed_query(model, query)

        kwargs: dict = {
            "query_embeddings": [q_emb],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            kwargs["where"] = where

        results = self._collection.query(**kwargs)

        ranks: dict[str, tuple[int, dict, str]] = {}
        if not results["ids"] or not results["ids"][0]:
            return ranks
        for rank, (cid, meta, doc) in enumerate(zip(
            results["ids"][0],
            results["metadatas"][0],
            results["documents"][0],
        ), start=1):
            ranks[cid] = (rank, meta, doc)
        return ranks

    # ── Sparse (BM25) ─────────────────────────────────────────────────────────
    def _bm25_ranks(
        self, query: str, top_k: int, allowed_ids: set[str] | None
    ) -> dict[str, tuple[int, dict, str]]:
        """Return {chunk_id: (rank, metadata, text)} from BM25 search."""
        tokenised = query.lower().split()
        scores = self._bm25.get_scores(tokenised)

        # Rank all docs, then optionally filter to allowed_ids, then take top_k
        indexed = list(range(len(scores)))
        indexed.sort(key=lambda i: scores[i], reverse=True)

        ranks: dict[str, tuple[int, dict, str]] = {}
        rank = 0
        for i in indexed:
            cid = self._bm25_chunk_ids[i]
            if allowed_ids is not None and cid not in allowed_ids:
                continue
            if scores[i] <= 0:
                continue
            rank += 1
            ranks[cid] = (rank, self._bm25_metas[i], self._bm25_texts[i])
            if rank >= top_k:
                break
        return ranks

    # ── RRF merge ──────────────────────────────────────────────────────────────
    def search(
        self,
        query: str,
        top_k: int | None = None,
        metadata_where: dict | None = None,
    ) -> list[RetrievedChunk]:
        """
        Run dense + BM25 search, merge with RRF, return top_k RetrievedChunks.

        metadata_where: a ChromaDB `where` filter dict (e.g. {"regime_applicability": "old"}).
                        Applied to dense search; BM25 is filtered to the same candidate ids.
        """
        top_k = top_k or settings.top_k_rerank
        k = settings.rrf_k

        dense = self._dense_ranks(query, settings.top_k_dense, metadata_where)

        # For BM25, if a metadata filter is active, restrict to ids that pass it.
        allowed_ids: set[str] | None = None
        if metadata_where is not None:
            allowed_ids = self._filter_bm25_ids(metadata_where)

        sparse = self._bm25_ranks(query, settings.top_k_bm25, allowed_ids)

        # RRF: score(d) = sum over retrievers of 1 / (k + rank_r(d))
        rrf_scores: dict[str, float] = {}
        chunk_info: dict[str, tuple[dict, str]] = {}
        dense_rank_map: dict[str, int] = {}
        bm25_rank_map: dict[str, int] = {}

        for cid, (rank, meta, doc) in dense.items():
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (k + rank)
            chunk_info[cid] = (meta, doc)
            dense_rank_map[cid] = rank

        for cid, (rank, meta, text) in sparse.items():
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + 1.0 / (k + rank)
            if cid not in chunk_info:
                chunk_info[cid] = (meta, text)
            bm25_rank_map[cid] = rank

        # Top-k by RRF score
        top_ids = heapq.nlargest(top_k, rrf_scores.keys(), key=lambda c: rrf_scores[c])

        results: list[RetrievedChunk] = []
        for cid in top_ids:
            meta, text = chunk_info[cid]
            results.append(RetrievedChunk(
                chunk_id=cid,
                text=self._display_text(cid, text),
                section_number=meta.get("section_number", ""),
                section_heading=meta.get("section_heading", ""),
                act_version=meta.get("act_version", ""),
                regime_applicability=meta.get("regime_applicability", ""),
                source_url=meta.get("source_url", ""),
                chunk_type=meta.get("chunk_type", ""),
                score=round(rrf_scores[cid], 6),
                dense_rank=dense_rank_map.get(cid),
                bm25_rank=bm25_rank_map.get(cid),
            ))
        return results

    def _display_text(self, chunk_id: str, fallback: str) -> str:
        """Get the raw display text for a chunk id from the BM25 store (has raw text)."""
        try:
            idx = self._bm25_chunk_ids.index(chunk_id)
            return self._bm25_texts[idx]
        except ValueError:
            return fallback

    def _filter_bm25_ids(self, where: dict) -> set[str]:
        """Return the set of BM25 chunk_ids whose metadata satisfies the `where` filter."""
        allowed: set[str] = set()
        for cid, meta in zip(self._bm25_chunk_ids, self._bm25_metas):
            if _meta_matches(meta, where):
                allowed.add(cid)
        return allowed


def _meta_matches(meta: dict, where: dict) -> bool:
    """
    Evaluate a simplified ChromaDB-style `where` filter against a metadata dict.
    Supports: equality, and $or / $and / $in operators.
    """
    for key, cond in where.items():
        if key == "$or":
            if not any(_meta_matches(meta, sub) for sub in cond):
                return False
        elif key == "$and":
            if not all(_meta_matches(meta, sub) for sub in cond):
                return False
        elif isinstance(cond, dict):
            for op, val in cond.items():
                if op == "$in":
                    if meta.get(key) not in val:
                        return False
                elif op == "$eq":
                    if meta.get(key) != val:
                        return False
                elif op == "$ne":
                    if meta.get(key) == val:
                        return False
                else:
                    return False
        else:
            if meta.get(key) != cond:
                return False
    return True
