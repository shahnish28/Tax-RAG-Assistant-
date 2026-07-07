"""
Build the ChromaDB vector index and BM25 keyword index from parsed+chunked sections.

Run once (or whenever sources change):
    python -m ingestion.build_index

What it does:
1. Parse all sections and FAQs from the static dataset
2. Chunk each section into ChunkMetadata objects (with contextual prefix)
3. Embed each chunk's embed_text with BGE
4. Upsert into ChromaDB (idempotent — safe to re-run)
5. Build and persist a BM25 index over the tokenized chunk texts
6. Print a summary report with metadata completeness check
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import ChunkMetadata
from ingestion.parse_act import load_all_sections, save_processed
from ingestion.chunk import build_chunks, validate_chunks
from ingestion.embed import get_embedder, embed_texts


def _get_chroma_collection():
    """Create or get the ChromaDB collection."""
    import chromadb

    settings.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(settings.chroma_persist_dir))

    # Use cosine similarity (BGE embeddings are L2-normalised)
    collection = client.get_or_create_collection(
        name=settings.chroma_collection_name,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def _build_bm25(chunks: list[ChunkMetadata]) -> None:
    """Build and persist a BM25 index over the chunk texts."""
    from rank_bm25 import BM25Okapi

    # Tokenise on whitespace + lowercase (adequate for legal text)
    corpus = [c.text.lower().split() for c in chunks]
    bm25 = BM25Okapi(corpus)

    # Persist alongside the chunk IDs so retrieval can reconstruct the chunk
    index_data = {
        "bm25": bm25,
        "chunk_ids": [c.chunk_id for c in chunks],
        "chunk_texts": [c.text for c in chunks],
        "chunk_metadata": [c.to_chroma_metadata() for c in chunks],
    }

    settings.bm25_index_path.parent.mkdir(parents=True, exist_ok=True)
    with settings.bm25_index_path.open("wb") as fh:
        pickle.dump(index_data, fh)

    print(f"[index] BM25 index saved: {settings.bm25_index_path} ({len(chunks)} docs)")


def _upsert_to_chroma(
    collection,
    chunks: list[ChunkMetadata],
    embeddings: list[list[float]],
) -> None:
    """Upsert chunks into ChromaDB in batches."""
    BATCH_SIZE = 100

    ids = [c.chunk_id for c in chunks]
    documents = [c.embed_text for c in chunks]  # stored for retrieval
    metadatas = [c.to_chroma_metadata() for c in chunks]

    total = len(chunks)
    for start in range(0, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)
        collection.upsert(
            ids=ids[start:end],
            embeddings=embeddings[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )
        print(f"[index] ChromaDB upserted {end}/{total} chunks...")


def _validate_metadata_completeness(chunks: list[ChunkMetadata]) -> int:
    """
    Check that every chunk has required non-null/non-empty metadata fields.
    Returns the count of chunks with violations (0 = all good).
    """
    required_fields = [
        "chunk_id", "text", "embed_text", "section_number",
        "act_version", "regime_applicability", "source_url", "chunk_type",
    ]
    violations = 0
    for c in chunks:
        for field in required_fields:
            val = getattr(c, field, None)
            if not val:
                print(f"[WARN] Chunk {c.chunk_id} missing required field: {field}")
                violations += 1
    return violations


def build_index() -> dict:
    """Full pipeline: parse → chunk → embed → index. Returns a summary dict."""
    print("\n" + "=" * 60)
    print("  INGESTION PIPELINE — Building index")
    print("=" * 60)

    # 1. Parse
    print("\n[1/5] Parsing sections and FAQs...")
    sections = load_all_sections()
    save_processed(sections)
    print(f"      {len(sections)} sections/FAQs parsed")

    # 2. Chunk
    print("\n[2/5] Chunking (section-aware, contextual prefix)...")
    chunks = build_chunks(sections)
    report = validate_chunks(chunks)
    print(f"      {report['total_chunks']} chunks created")
    print(f"      avg tokens: {report['avg_tokens']}, max: {report['max_tokens']}")
    for chunk_type, count in sorted(report["by_type"].items()):
        print(f"        {chunk_type:15s}: {count}")

    # 3. Validate metadata
    print("\n[3/5] Validating metadata completeness...")
    violations = _validate_metadata_completeness(chunks)
    if violations:
        raise ValueError(f"{violations} metadata violation(s). Fix before indexing.")
    print(f"      0 violations — all required fields present")

    # 4. Embed
    print("\n[4/5] Embedding chunks with BGE...")
    model = get_embedder()
    embed_texts_list = [c.embed_text for c in chunks]
    embeddings = embed_texts(model, embed_texts_list, show_progress=True)
    print(f"      {len(embeddings)} embeddings generated (dim={len(embeddings[0])})")

    # 5. Index
    print("\n[5/5] Building ChromaDB + BM25 index...")
    collection = _get_chroma_collection()
    _upsert_to_chroma(collection, chunks, embeddings)
    _build_bm25(chunks)

    final_count = collection.count()
    print(f"\n[index] ChromaDB collection '{settings.chroma_collection_name}': {final_count} documents")

    print("\n" + "=" * 60)
    print("  Index build complete.")
    print("=" * 60 + "\n")

    return {
        "sections_parsed": len(sections),
        "chunks_created": len(chunks),
        "chroma_count": final_count,
        "metadata_violations": violations,
        **report,
    }


if __name__ == "__main__":
    summary = build_index()
    print(json.dumps(summary, indent=2))
