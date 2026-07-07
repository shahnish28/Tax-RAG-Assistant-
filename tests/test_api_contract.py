"""
API contract tests — verify endpoint shapes and rule-engine invariants.

These run WITHOUT an API key (generation is skipped; rule engine is always available).

Run:
    pytest tests/test_api_contract.py -v
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.api.main import app

client = TestClient(app)


# ─── Health ──────────────────────────────────────────────────────────────────

def test_health_returns_ok():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "llm_available" in body
    assert "supported_assessment_years" in body


# ─── /ask ────────────────────────────────────────────────────────────────────

def test_ask_returns_required_fields():
    r = client.post("/ask", json={"question": "What is the 80C deduction limit?"})
    assert r.status_code == 200
    body = r.json()
    assert "question" in body
    assert "answer" in body
    assert "citations" in body
    assert "disclaimer" in body
    assert "rule_engine_used" in body
    assert isinstance(body["citations"], list)


def test_ask_out_of_scope_returns_answer_not_error():
    r = client.post("/ask", json={"question": "What is the GST rate on food?"})
    assert r.status_code == 200
    body = r.json()
    # Should get an answer (refusal message), not an HTTP error
    assert body["answer"]


def test_ask_unsupported_ay_returns_refusal():
    r = client.post("/ask", json={
        "question": "What is the 80C limit for AY2030-31?",
        "assessment_year": "AY2025-26",
    })
    assert r.status_code == 200
    body = r.json()
    assert "AY2030-31" in body["answer"] or "not" in body["answer"].lower()


def test_ask_disclaimer_always_present():
    r = client.post("/ask", json={"question": "What is the standard deduction?"})
    assert r.status_code == 200
    body = r.json()
    assert body["disclaimer"]
    assert len(body["disclaimer"]) > 20


# ─── /compare-regime ─────────────────────────────────────────────────────────

def test_compare_regime_returns_required_fields():
    r = client.post("/compare-regime", json={
        "gross_total_income": 1_000_000,
        "claimed_deductions": {"80C": 150_000},
        "assessment_year": "AY2025-26",
    })
    assert r.status_code == 200
    body = r.json()

    # CRITICAL: tax_saving must be present and pre-computed by rule engine
    # The frontend must never derive or recompute this.
    assert "tax_saving" in body, "tax_saving MUST be present (frontend cannot compute it)"
    assert isinstance(body["tax_saving"], int)

    assert "lower_regime" in body
    assert body["lower_regime"] in ("old", "new")
    assert "old" in body
    assert "new" in body
    assert "disclaimer" in body

    # Verify sub-fields on each regime
    for regime_key in ("old", "new"):
        d = body[regime_key]
        for field in ("taxable_income", "tax_before_rebate", "rebate_87a",
                      "surcharge", "cess", "total_tax", "slab_breakdown", "rules_applied"):
            assert field in d, f"missing {field} in {regime_key} regime detail"

    # tax_saving = |old_total - new_total|
    expected_saving = abs(body["old"]["total_tax"] - body["new"]["total_tax"])
    assert body["tax_saving"] == expected_saving


def test_compare_regime_numeric_determinism():
    """Same inputs must produce identical outputs across two calls."""
    payload = {
        "gross_total_income": 1_500_000,
        "claimed_deductions": {"80C": 150_000, "80D": 25_000},
        "assessment_year": "AY2025-26",
        "age_category": "below_60",
    }
    r1 = client.post("/compare-regime", json=payload).json()
    r2 = client.post("/compare-regime", json=payload).json()
    assert r1["old"]["total_tax"] == r2["old"]["total_tax"]
    assert r1["new"]["total_tax"] == r2["new"]["total_tax"]
    assert r1["tax_saving"] == r2["tax_saving"]


def test_compare_regime_invalid_ay_returns_422():
    r = client.post("/compare-regime", json={
        "gross_total_income": 1_000_000,
        "assessment_year": "AY2099-00",
    })
    assert r.status_code == 422


def test_compare_regime_zero_income_rejected():
    r = client.post("/compare-regime", json={"gross_total_income": 0})
    assert r.status_code == 422
