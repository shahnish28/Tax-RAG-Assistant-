"""
Query decomposition for compound tax questions.

A compound question like "I have a home loan and pay rent and contribute to NPS —
what can I claim?" should be broken into topic-focused sub-queries so each topic's
chunk is retrieved independently, then synthesised downstream.

LEAKAGE GUARD (see Part 4 of the project bible):
The LLM decomposer returns ONLY a list of sub-query strings — the structured output
schema has no answer/number field, so it physically cannot compute or return tax
figures. This is enforced by the output schema, not just by the prompt.

Public API
----------
decompose(query) -> list[str]
    Returns sub-queries; for a simple query returns [query] unchanged.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from retrieval.llm_client import is_available, get_client, get_groq_client, active_models

_MAX_SUBQUERIES = 4

# Topic keywords used by the heuristic fallback decomposer
_TOPIC_PATTERNS: list[tuple[str, str]] = [
    (r"\bhome\s+loan\b|\bhousing\s+loan\b|\bhouse\s+loan\b|\bemi\b", "home loan interest deduction Section 24(b)"),
    (r"\bhra\b|\bhouse\s+rent\s+allowance\b|\brent\b", "HRA exemption Section 10(13A) for rent paid"),
    (r"\bnps\b|\bpension\s+scheme\b|\bnational\s+pension\b", "NPS deduction Section 80CCD(1B) and 80CCD(2)"),
    (r"\b80c\b|\bppf\b|\belss\b|\blife\s+insurance\b", "Section 80C deduction limit for investments"),
    (r"\b80d\b|\bhealth\s+insurance\b|\bmedical\s+insurance\b", "Section 80D health insurance deduction"),
    (r"\b80e\b|\beducation\s+loan\b", "Section 80E education loan interest deduction"),
    (r"\bsavings\s+(account|bank)\b|\b80tta\b|\b80ttb\b", "savings account interest deduction 80TTA 80TTB"),
    (r"\bdonation\b|\b80g\b", "Section 80G donation deduction"),
]

_COMPOUND_SIGNALS = re.compile(
    r"\band\b|\balso\b|\bplus\b|\balong\s+with\b|,",
    re.IGNORECASE,
)


def _looks_compound(query: str) -> bool:
    """Heuristic: does the query touch more than one distinct topic?"""
    topics_hit = sum(1 for pat, _ in _TOPIC_PATTERNS if re.search(pat, query, re.IGNORECASE))
    return topics_hit >= 2 and bool(_COMPOUND_SIGNALS.search(query))


def _heuristic_decompose(query: str) -> list[str]:
    """Fallback decomposer using topic-keyword matching (no LLM)."""
    if not _looks_compound(query):
        return [query]

    sub_queries: list[str] = []
    for pat, canonical in _TOPIC_PATTERNS:
        if re.search(pat, query, re.IGNORECASE):
            sub_queries.append(canonical)
            if len(sub_queries) >= _MAX_SUBQUERIES:
                break

    return sub_queries or [query]


def _llm_decompose(query: str) -> list[str]:
    """Decompose a compound question into sub-queries using the active LLM provider."""
    _, cheap_model = active_models()

    system = (
        "You are a query decomposition tool for an India income-tax retrieval system. "
        "Break a compound tax question into topic-focused SEARCH sub-queries. "
        "Respond ONLY with valid JSON matching: "
        '{\"is_compound\": bool, \"sub_queries\": [\"string\", ...]}. '
        "Rules: each sub-query is a short search phrase — NEVER an answer or a rupee figure. "
        "Max 4 sub-queries. If simple, return the original question as the single item."
    )
    user = f"Question: {query}"

    if settings.llm_provider == "groq":
        client = get_groq_client()
        resp = client.chat.completions.create(
            model=cheap_model,
            max_tokens=512,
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
                "is_compound": {"type": "boolean"},
                "sub_queries": {
                    "type": "array",
                    "items": {"type": "string"},
                    "maxItems": _MAX_SUBQUERIES,
                },
            },
            "required": ["is_compound", "sub_queries"],
            "additionalProperties": False,
        }
        resp = client.messages.create(
            model=cheap_model,
            max_tokens=512,
            thinking={"type": "adaptive"},
            output_config={"format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": f"{system}\n\n{user}"}],
        )
        text = next((b.text for b in resp.content if b.type == "text"), "")

    data = json.loads(text)
    subs = [s.strip() for s in data.get("sub_queries", []) if s.strip()]
    subs = [s for s in subs if not re.search(r"(?:rs\.?|₹)\s?[\d,]+", s, re.IGNORECASE)]
    return subs[:_MAX_SUBQUERIES] or [query]


def decompose(query: str) -> list[str]:
    """
    Decompose a compound question into sub-queries.
    Uses Claude if available, otherwise a topic-keyword heuristic.
    Always returns at least [query].
    """
    if is_available():
        try:
            return _llm_decompose(query)
        except Exception as exc:  # noqa: BLE001 — degrade gracefully
            print(f"[query_rewriter] LLM decompose failed ({exc}); using heuristic")
            return _heuristic_decompose(query)
    return _heuristic_decompose(query)
