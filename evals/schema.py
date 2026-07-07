"""Pydantic models for the golden evaluation set."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ExpectedNumeric(BaseModel):
    present: bool
    value: int | None = None           # exact rupee figure; None means "numeric present but no fixed expected value"
    field: str | None = None           # which SlabResult / RegimeComparison field


class GoldenPair(BaseModel):
    id: str = Field(pattern=r"^GE-\d{3}$")
    category: Literal[
        "single_deduction",
        "slab_computation",
        "regime_comparison",
        "compound_question",
        "rebate_surcharge_edge",
        "section_mapping",
        "out_of_scope_refusal",
        "no_source_refusal",
    ]
    question: str
    expected_citations: list[str] = Field(default_factory=list)
    expected_numeric: ExpectedNumeric
    expected_answer_contains: list[str] = Field(default_factory=list)
    must_refuse: bool = False
    assessment_year: str | None = None
    regime: Literal["old", "new"] | None = None
    notes: str = ""

    class Config:
        extra = "forbid"
