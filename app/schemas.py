"""
Pydantic models for the application layer.

- ChunkMetadata: the metadata attached to every document chunk in the vector store.
  The ingestion pipeline must produce valid ChunkMetadata for each chunk; build_index.py
  validates before inserting.
- RetrievedChunk: what the retrieval layer returns to the orchestrator.
- AskRequest / AskResponse: FastAPI request/response models for POST /ask.
- RegimeCompareRequest / RegimeCompareResponse: for POST /compare-regime.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


# ─────────────────────────────────────────────────────────────────────────────
# Vector-store chunk metadata (stored in ChromaDB metadata dict)
# ─────────────────────────────────────────────────────────────────────────────

class ChunkMetadata(BaseModel):
    """
    Every chunk that enters the vector store must conform to this schema.
    Required fields are non-nullable; optional fields may be None.
    """

    chunk_id: str = Field(
        description="Stable unique ID — format '{act_version}:{section_number}:{sub_id}'"
    )
    text: str = Field(description="Raw chunk text shown to users and placed in prompts")
    embed_text: str = Field(
        description=(
            "Text actually embedded — includes contextual prefix: "
            "'{act_version} | {chapter_title} | {section_number} {section_heading}\\n\\n{text}'"
        )
    )
    section_number: str = Field(description="e.g. '80CCD(1B)', '87A', '24(b)'")
    section_heading: str
    chapter: str = Field(description="e.g. 'VI-A', 'IV', 'XII-A'")
    chapter_title: str
    act_version: Literal["1961", "2025"]
    mapped_section: str | None = Field(
        default=None,
        description="Counterpart section in the other Act, from section_map.json"
    )
    regime_applicability: Literal["old", "new", "both"]
    assessment_year: str | None = Field(
        default=None,
        description="Relevant AY, e.g. 'AY2025-26'; None if year-agnostic"
    )
    effective_date: str | None = None   # ISO date or None
    superseded_by: str | None = None    # section that supersedes this one, if any
    source_url: str = Field(description="URL where this text was sourced from")
    chunk_type: Literal[
        "deduction", "exemption", "slab", "procedure", "faq", "circular"
    ]
    tokens: int = Field(ge=1, description="Token count of embed_text")

    class Config:
        extra = "forbid"

    def to_chroma_metadata(self) -> dict:
        """
        Convert to a flat dict for ChromaDB metadata storage.
        ChromaDB only supports str/int/float/bool — None becomes "".
        """
        return {
            "chunk_id": self.chunk_id,
            "section_number": self.section_number,
            "section_heading": self.section_heading,
            "chapter": self.chapter,
            "chapter_title": self.chapter_title,
            "act_version": self.act_version,
            "mapped_section": self.mapped_section or "",
            "regime_applicability": self.regime_applicability,
            "assessment_year": self.assessment_year or "",
            "effective_date": self.effective_date or "",
            "superseded_by": self.superseded_by or "",
            "source_url": self.source_url,
            "chunk_type": self.chunk_type,
            "tokens": self.tokens,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Retrieval layer
# ─────────────────────────────────────────────────────────────────────────────

class RetrievedChunk(BaseModel):
    chunk_id: str
    text: str
    section_number: str
    section_heading: str
    act_version: str
    regime_applicability: str
    source_url: str
    chunk_type: str
    score: float = Field(description="Combined RRF + reranker score; higher = more relevant")
    dense_rank: int | None = None
    bm25_rank: int | None = None


# ─────────────────────────────────────────────────────────────────────────────
# Inline citation in a generated response
# ─────────────────────────────────────────────────────────────────────────────

class Citation(BaseModel):
    section_number: str
    section_heading: str
    act_version: str
    source_url: str
    excerpt: str = Field(description="Short verbatim excerpt supporting the claim")


# ─────────────────────────────────────────────────────────────────────────────
# API request / response models
# ─────────────────────────────────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    assessment_year: str | None = Field(
        default="AY2025-26",
        description="Override AY; defaults to current year"
    )
    regime_hint: Literal["old", "new"] | None = Field(
        default=None,
        description="Optional hint; if provided, filters retrieved chunks"
    )


class AskResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    rule_engine_used: bool = Field(
        description="True if a numeric computation was performed by the rule engine"
    )
    disclaimer: str
    sub_queries: list[str] = Field(
        default_factory=list,
        description="Decomposed sub-queries if query decomposition was applied"
    )


class RegimeCompareRequest(BaseModel):
    gross_total_income: int = Field(gt=0, description="Annual gross income in rupees (before std deduction)")
    claimed_deductions: dict[str, int] = Field(
        default_factory=dict,
        description="Map of section key to claimed amount, e.g. {'80C': 150000}"
    )
    assessment_year: str = "AY2025-26"
    age_category: Literal["below_60", "senior_60_80", "super_senior_80"] = "below_60"
    is_salaried: bool = True


class SlabBreakdownItem(BaseModel):
    lower: int
    upper: int | None
    rate: float
    taxable_in_band: int
    tax_in_band: int


class RegimeTaxDetail(BaseModel):
    regime: str
    taxable_income: int
    tax_before_rebate: int
    rebate_87a: int
    tax_after_rebate: int
    surcharge: int
    cess: int
    total_tax: int
    slab_breakdown: list[SlabBreakdownItem]
    rules_applied: list[str]


class RegimeCompareResponse(BaseModel):
    old: RegimeTaxDetail
    new: RegimeTaxDetail
    lower_regime: str
    tax_saving: int
    disclaimer: str
