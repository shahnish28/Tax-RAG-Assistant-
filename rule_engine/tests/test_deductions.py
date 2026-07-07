"""Tests for rule_engine/deductions.py"""
from __future__ import annotations

import pytest

from rule_engine.deductions import compute_deductions, _80CCE_CAP
from rule_engine.models import DeductionResult, Regime

AY = "AY2025-26"


class TestIndividualCaps:
    def test_80c_within_cap(self):
        r = compute_deductions(1_000_000, {"80C": 100_000}, Regime.OLD, AY)
        assert r.allowed["80C"] == 100_000
        assert len(r.cap_violations) == 0

    def test_80c_over_cap(self):
        r = compute_deductions(1_000_000, {"80C": 200_000}, Regime.OLD, AY)
        assert r.allowed["80C"] == 150_000
        assert any("80C" in v for v in r.cap_violations)

    def test_80ccd_1b_cap_50k(self):
        r = compute_deductions(1_000_000, {"80CCD_1B": 60_000}, Regime.OLD, AY)
        assert r.allowed["80CCD_1B"] == 50_000

    def test_80d_within_cap_25k(self):
        r = compute_deductions(1_000_000, {"80D": 20_000}, Regime.OLD, AY)
        assert r.allowed["80D"] == 20_000

    def test_80tta_cap_10k(self):
        r = compute_deductions(1_000_000, {"80TTA": 15_000}, Regime.OLD, AY)
        assert r.allowed["80TTA"] == 10_000

    def test_80ttb_cap_50k(self):
        r = compute_deductions(1_000_000, {"80TTB": 60_000}, Regime.OLD, AY)
        assert r.allowed["80TTB"] == 50_000

    def test_home_loan_interest_24b_cap(self):
        r = compute_deductions(1_000_000, {"home_loan_interest_24b": 250_000}, Regime.OLD, AY)
        assert r.allowed["home_loan_interest_24b"] == 200_000

    def test_zero_claimed_ignored(self):
        r = compute_deductions(1_000_000, {"80C": 0, "80D": 10_000}, Regime.OLD, AY)
        assert "80C" not in r.allowed


class Test80CCECombinedCeiling:
    def test_combined_exactly_at_ceiling(self):
        # 80C + 80CCD_1 = 1.5L — combined = 1.5L, no violation
        r = compute_deductions(1_000_000, {"80C": 100_000, "80CCD_1": 50_000}, Regime.OLD, AY)
        total = r.allowed.get("80C", 0) + r.allowed.get("80CCD_1", 0)
        assert total == 150_000
        assert not any("80CCE" in v for v in r.cap_violations)

    def test_combined_over_ceiling(self):
        # 80C=150k + 80CCD_1=100k = 250k > 150k ceiling
        r = compute_deductions(1_000_000, {"80C": 150_000, "80CCD_1": 100_000}, Regime.OLD, AY)
        total_after = r.allowed.get("80C", 0) + r.allowed.get("80CCD_1", 0)
        assert total_after == _80CCE_CAP
        assert any("80CCE" in v for v in r.cap_violations)

    def test_80ccd_1b_excluded_from_80cce(self):
        # 80CCD_1B is NOT part of 80CCE — it's an extra deduction
        r = compute_deductions(1_000_000, {"80C": 150_000, "80CCD_1B": 50_000}, Regime.OLD, AY)
        assert r.allowed.get("80CCD_1B") == 50_000
        assert r.allowed.get("80C") == 150_000

    def test_full_80cce_plus_80ccd_1b(self):
        r = compute_deductions(
            1_000_000,
            {"80C": 150_000, "80CCD_1B": 50_000},
            Regime.OLD,
            AY,
        )
        assert r.total_allowed == 200_000


class TestNewRegimeRestrictions:
    def test_80c_disallowed_new_regime(self):
        r = compute_deductions(1_000_000, {"80C": 150_000}, Regime.NEW, AY)
        assert "80C" not in r.allowed
        assert "80C" in r.disallowed_under_new

    def test_80d_disallowed_new_regime(self):
        r = compute_deductions(1_000_000, {"80D": 25_000}, Regime.NEW, AY)
        assert "80D" not in r.allowed

    def test_80ccd_2_allowed_new_regime(self):
        r = compute_deductions(1_000_000, {"80CCD_2": 100_000}, Regime.NEW, AY)
        assert r.allowed.get("80CCD_2") == 100_000

    def test_multiple_disallowed_new(self):
        r = compute_deductions(
            1_000_000,
            {"80C": 150_000, "80D": 25_000, "80CCD_2": 80_000},
            Regime.NEW,
            AY,
        )
        assert "80CCD_2" in r.allowed
        assert "80C" not in r.allowed
        assert "80D" not in r.allowed
        assert r.total_allowed == 80_000


class TestNetTaxableIncome:
    def test_net_taxable_correct(self):
        r = compute_deductions(1_000_000, {"80C": 150_000, "80D": 25_000}, Regime.OLD, AY)
        assert r.net_taxable_income == 1_000_000 - r.total_allowed

    def test_deductions_cannot_exceed_income(self):
        # Claim more than the gross income — net should be 0, not negative
        r = compute_deductions(100_000, {"80C": 150_000}, Regime.OLD, AY)
        assert r.net_taxable_income == 0

    def test_empty_claims(self):
        r = compute_deductions(1_000_000, {}, Regime.OLD, AY)
        assert r.total_allowed == 0
        assert r.net_taxable_income == 1_000_000


class TestImmutability:
    def test_result_frozen(self):
        r = compute_deductions(1_000_000, {"80C": 100_000}, Regime.OLD, AY)
        with pytest.raises(Exception):
            r.total_allowed = 0  # type: ignore
