"""
Metadata pre-filtering: narrow the candidate set BEFORE semantic scoring when
the query clearly implies a regime or an assessment year.

Why filter first (not rely on embeddings): a query like "80C under the new regime"
should never surface old-regime-only chunks. Embedding similarity does not reliably
encode "regime applicability" — explicit metadata filtering guarantees correctness.

Public API
----------
build_where_filter(query, regime_hint, assessment_year) -> dict | None
    Returns a ChromaDB-style `where` dict, or None if no filter is warranted.
"""
from __future__ import annotations

import re

# Regime keywords → 'old' / 'new'
_NEW_REGIME_PAT = re.compile(
    r"\bnew\s+(tax\s+)?regime\b|\b115\s?bac\b|\bnew\s+scheme\b",
    re.IGNORECASE,
)
_OLD_REGIME_PAT = re.compile(
    r"\bold\s+(tax\s+)?regime\b|\bold\s+scheme\b",
    re.IGNORECASE,
)

# Assessment year patterns: "AY2025-26", "AY 2025-26", "FY2024-25", "2025-26"
_AY_PAT = re.compile(r"\b(?:AY|FY)?\s?(20\d{2})[-\s]?(\d{2})\b", re.IGNORECASE)


def detect_regime(query: str) -> str | None:
    """Return 'old', 'new', or None based on explicit regime mention in the query."""
    if _NEW_REGIME_PAT.search(query):
        return "new"
    if _OLD_REGIME_PAT.search(query):
        return "old"
    return None


def detect_assessment_year(query: str) -> str | None:
    """
    Return an 'AYyyyy-yy' string if the query mentions a specific year, else None.
    Handles 'FY2024-25' by converting to the corresponding AY (AY = FY + 1).
    """
    m = _AY_PAT.search(query)
    if not m:
        return None

    year_full = int(m.group(1))
    prefix = query[max(0, m.start() - 3):m.start()].upper()

    # If the query said FY, convert to AY (assessment year = financial year + 1)
    if "FY" in prefix:
        ay_start = year_full + 1
        return f"AY{ay_start}-{str((ay_start + 1) % 100).zfill(2)}"

    # Otherwise treat as AY directly
    return f"AY{year_full}-{m.group(2)}"


def build_where_filter(
    query: str,
    regime_hint: str | None = None,
    assessment_year: str | None = None,
) -> dict | None:
    """
    Build a ChromaDB `where` filter from explicit hints and query text.

    Regime filter: a chunk with regime_applicability="both" is ALWAYS included
    (it applies to whatever regime the user asked about). So a 'new' filter matches
    regime_applicability in ("new", "both").

    Assessment year filter: chunks with empty assessment_year ("") are year-agnostic
    and always included; year-specific chunks must match.

    Returns None if no filter is warranted (avoids over-filtering).
    """
    conditions: list[dict] = []

    # Regime
    regime = regime_hint or detect_regime(query)
    if regime in ("old", "new"):
        conditions.append({
            "regime_applicability": {"$in": [regime, "both"]}
        })

    # Assessment year
    ay = assessment_year or detect_assessment_year(query)
    if ay:
        conditions.append({
            "$or": [
                {"assessment_year": ay},
                {"assessment_year": ""},   # year-agnostic chunks
            ]
        })

    if not conditions:
        return None
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}
