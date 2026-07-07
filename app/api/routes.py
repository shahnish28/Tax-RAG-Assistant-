"""
FastAPI route handlers for the India Income-Tax RAG Assistant.

Endpoints:
  GET  /health              — liveness probe
  POST /ask                 — RAG pipeline: scope-check → retrieve → rule-engine → generate
  POST /compare-regime      — pure rule-engine regime comparison (no LLM)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter, HTTPException

from app.config import settings
from app.orchestrator import ask as orchestrator_ask
from app.schemas import (
    AskRequest,
    AskResponse,
    RegimeCompareRequest,
    RegimeCompareResponse,
    RegimeTaxDetail,
    SlabBreakdownItem,
)
from retrieval.llm_client import is_available
from rule_engine.models import AgeCategory, Regime
from rule_engine.regime_comparator import compare_regimes

router = APIRouter()


# ─── Health ──────────────────────────────────────────────────────────────────

@router.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_available": is_available(),
        "supported_assessment_years": ["AY2024-25", "AY2025-26"],
    }


# ─── Ask ─────────────────────────────────────────────────────────────────────

@router.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    """
    Full RAG pipeline.

    The rule engine handles all numeric computation; the LLM only narrates.
    Every answer carries inline section citations and a mandatory disclaimer.
    """
    ay = body.assessment_year or "AY2025-26"
    result = orchestrator_ask(
        body.question,
        regime_hint=body.regime_hint,
        assessment_year=ay,
        use_rerank=True,
    )
    return result.to_ask_response()


# ─── Compare regime ───────────────────────────────────────────────────────────

def _age_cat(s: str) -> AgeCategory:
    return {
        "below_60": AgeCategory.BELOW_60,
        "senior_60_80": AgeCategory.SENIOR_60_80,
        "super_senior_80": AgeCategory.SUPER_SENIOR_80,
    }.get(s, AgeCategory.BELOW_60)


@router.post("/compare-regime", response_model=RegimeCompareResponse)
def compare_regime(body: RegimeCompareRequest) -> RegimeCompareResponse:
    """
    Pure rule-engine regime comparison — zero LLM involvement.

    Returns fully-computed old/new tax figures plus tax_saving and lower_regime.
    The frontend must render these fields directly; it must never derive or recompute them.
    """
    try:
        cmp = compare_regimes(
            gross_total_income=body.gross_total_income,
            claimed_deductions=body.claimed_deductions,
            assessment_year=body.assessment_year,
            age_category=_age_cat(body.age_category),
            is_salaried=body.is_salaried,
        )
    except (ValueError, KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    def _detail(slab_res) -> RegimeTaxDetail:
        return RegimeTaxDetail(
            regime=slab_res.regime.value,
            taxable_income=slab_res.taxable_income,
            tax_before_rebate=slab_res.tax_before_rebate,
            rebate_87a=slab_res.rebate_87a,
            tax_after_rebate=slab_res.tax_after_rebate,
            surcharge=slab_res.surcharge,
            cess=slab_res.cess,
            total_tax=slab_res.total_tax,
            slab_breakdown=[
                SlabBreakdownItem(
                    lower=b.lower,
                    upper=b.upper,
                    rate=b.rate,
                    taxable_in_band=b.taxable_in_band,
                    tax_in_band=b.tax_in_band,
                )
                for b in slab_res.slab_breakdown
            ],
            rules_applied=list(slab_res.rules_applied),
        )

    return RegimeCompareResponse(
        old=_detail(cmp.old),
        new=_detail(cmp.new),
        lower_regime=cmp.lower_regime.value,
        tax_saving=cmp.tax_saving,
        disclaimer=settings.disclaimer,
    )
