"""
CLI retrieval inspector — test both dense and BM25 retrieval for a given query.

Usage:
    python -m ingestion.inspect "80CCD(1B)"
    python -m ingestion.inspect "home loan interest deduction" --top 5
    python -m ingestion.inspect "87A rebate new regime" --mode dense
"""
from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


def _dense_search(query: str, top_k: int = 5) -> list[dict]:
    """Search ChromaDB using the query's BGE embedding."""
    import chromadb
    from ingestion.embed import get_embedder, embed_query

    client = chromadb.PersistentClient(path=str(settings.chroma_persist_dir))
    collection = client.get_collection(settings.chroma_collection_name)

    model = get_embedder()
    q_emb = embed_query(model, query)

    results = collection.query(
        query_embeddings=[q_emb],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for i, (doc, meta, dist) in enumerate(zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    )):
        hits.append({
            "rank": i + 1,
            "score": round(1 - dist, 4),  # cosine similarity from distance
            "section_number": meta.get("section_number", ""),
            "section_heading": meta.get("section_heading", ""),
            "chunk_type": meta.get("chunk_type", ""),
            "chunk_id": meta.get("chunk_id", ""),
            "text_preview": doc[:200].replace("\n", " "),
        })
    return hits


def _bm25_search(query: str, top_k: int = 5) -> list[dict]:
    """Search the BM25 index for the query."""
    if not settings.bm25_index_path.exists():
        raise FileNotFoundError(
            f"BM25 index not found at {settings.bm25_index_path}. "
            "Run: python -m ingestion.build_index"
        )

    with settings.bm25_index_path.open("rb") as fh:
        index_data = pickle.load(fh)

    bm25 = index_data["bm25"]
    chunk_ids = index_data["chunk_ids"]
    chunk_texts = index_data["chunk_texts"]
    chunk_metas = index_data["chunk_metadata"]

    tokenised_query = query.lower().split()
    scores = bm25.get_scores(tokenised_query)

    # Get top-k indices
    import heapq
    top_indices = heapq.nlargest(top_k, range(len(scores)), key=lambda i: scores[i])

    hits = []
    for rank, idx in enumerate(top_indices, 1):
        meta = chunk_metas[idx]
        hits.append({
            "rank": rank,
            "score": round(float(scores[idx]), 4),
            "section_number": meta.get("section_number", ""),
            "section_heading": meta.get("section_heading", ""),
            "chunk_type": meta.get("chunk_type", ""),
            "chunk_id": chunk_ids[idx],
            "text_preview": chunk_texts[idx][:200].replace("\n", " "),
        })
    return hits


def _print_results(title: str, hits: list[dict]) -> None:
    print(f"\n  {title}")
    print("  " + "-" * 60)
    for h in hits:
        print(f"  #{h['rank']:2d} [score={h['score']:7.4f}]  {h['section_number']:20s}  {h['chunk_type']}")
        print(f"       {h['section_heading'][:70]}")
        print(f"       {h['text_preview'][:100]}...")
        print()


def inspect(query: str, top_k: int = 5, mode: str = "both") -> None:
    print(f"\n  Query: {query!r}  (top_k={top_k}, mode={mode})")
    print("=" * 70)

    if mode in ("dense", "both"):
        try:
            hits = _dense_search(query, top_k)
            _print_results("DENSE (BGE cosine similarity)", hits)
        except Exception as exc:
            print(f"  [dense search error] {exc}")

    if mode in ("bm25", "both"):
        try:
            hits = _bm25_search(query, top_k)
            _print_results("BM25 (keyword match)", hits)
        except Exception as exc:
            print(f"  [BM25 search error] {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect retrieval results for a query")
    parser.add_argument("query", help="Search query, e.g. '80CCD(1B)'")
    parser.add_argument("--top", "-k", type=int, default=5, help="Number of results (default 5)")
    parser.add_argument(
        "--mode", choices=["dense", "bm25", "both"], default="both",
        help="Retrieval mode (default: both)"
    )
    args = parser.parse_args()
    inspect(args.query, args.top, args.mode)


if __name__ == "__main__":
    main()
