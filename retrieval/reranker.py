"""
Reranker: rescore the top candidates from hybrid search for relevance to the query.

Uses an LLM reranker (claude-haiku-4-5) rather than a separate cross-encoder model —
one fewer model to host, and quality is strong for this small candidate set.

LEAKAGE GUARD (see Part 4 of the project bible):
The reranker returns ONLY structured {chunk_id, score} pairs. Its text output is
never used as an answer. The output schema has no answer/number field.

Fallback: if no API key, returns the candidates unchanged (RRF order preserved).

Public API
----------
rerank(query, candidates, top_k) -> list[RetrievedChunk]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import RetrievedChunk
from retrieval.llm_client import is_available, get_client, get_groq_client, active_models


def _llm_rerank(query: str, candidates: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
    """Score each candidate's relevance 0-1 using the active LLM; return top_k by score."""
    _, cheap_model = active_models()

    cand_blocks = []
    for i, c in enumerate(candidates):
        preview = c.text[:400].replace("\n", " ")
        cand_blocks.append(
            f"[{i}] section={c.section_number} | {c.section_heading}\n    {preview}"
        )
    candidates_text = "\n\n".join(cand_blocks)

    system = (
        "You are a relevance-scoring tool for an India income-tax retrieval system. "
        "Score how well each candidate passage answers the user query. "
        'Respond ONLY with valid JSON: {"scores": [{"index": int, "relevance": float}, ...]}. '
        "relevance is 0.0 (irrelevant) to 1.0 (directly answers). "
        "Do NOT answer the query. Do NOT include any tax figures."
    )
    user = f"Query: {query}\n\nCandidates:\n{candidates_text}"

    if settings.llm_provider == "groq":
        client = get_groq_client()
        resp = client.chat.completions.create(
            model=cheap_model,
            max_tokens=1024,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        text = resp.choices[0].message.content or ""
    else:
        client = get_client()
        schema = {
            "type": "object",
            "properties": {
                "scores": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "index": {"type": "integer"},
                            "relevance": {"type": "number"},
                        },
                        "required": ["index", "relevance"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["scores"],
            "additionalProperties": False,
        }
        resp = client.messages.create(
            model=cheap_model,
            max_tokens=1024,
            thinking={"type": "adaptive"},
            output_config={"format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": f"{system}\n\n{user}"}],
        )
        text = next((b.text for b in resp.content if b.type == "text"), "")

    data = json.loads(text)

    # Map index -> relevance
    rel_by_idx: dict[int, float] = {}
    for item in data.get("scores", []):
        idx = item.get("index")
        rel = item.get("relevance")
        if isinstance(idx, int) and 0 <= idx < len(candidates):
            rel_by_idx[idx] = float(rel)

    # Reorder: those scored, by relevance desc; unscored keep original relative order at the end
    scored = sorted(rel_by_idx.keys(), key=lambda i: rel_by_idx[i], reverse=True)
    unscored = [i for i in range(len(candidates)) if i not in rel_by_idx]
    ordered_indices = scored + unscored

    reranked: list[RetrievedChunk] = []
    for i in ordered_indices[:top_k]:
        c = candidates[i]
        # Attach the reranker score (overwrites RRF score for display)
        reranked.append(c.model_copy(update={"score": rel_by_idx.get(i, c.score)}))
    return reranked


def rerank(
    query: str,
    candidates: list[RetrievedChunk],
    top_k: int | None = None,
) -> list[RetrievedChunk]:
    """
    Rerank candidates by relevance to the query.
    Uses Claude if available; otherwise returns candidates unchanged (RRF order).
    """
    top_k = top_k or settings.top_k_rerank
    if not candidates:
        return []

    if is_available():
        try:
            return _llm_rerank(query, candidates, top_k)
        except Exception as exc:  # noqa: BLE001 — degrade gracefully
            print(f"[reranker] LLM rerank failed ({exc}); using RRF order")

    return candidates[:top_k]
