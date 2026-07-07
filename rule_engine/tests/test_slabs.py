"""Tests for rule_engine/slabs.py"""
from __future__ import annotations

import pytest

from rule_engine.models import AgeCategory, Regime
from rule_engine.slabs import compute_slab_tax, load_slab_config

AY = "AY2025-26"
AY2 = "AY2024-25"


# ─────────────────────────────────────────────────────────────────────────────
# Config loading
# ─────────────────────────────────────────────────────────────────────────────

class TestLoadConfig:
    def test_loads_known_ay(self):
        cfg = load_slab_config(AY)
        assert cfg["_meta"]["assessment_year"] == AY

    def test_raises_on_unknown_ay(self):
        with pytest.raises(FileNotFoundError, match="AY2099-00"):
            load_slab_config("AY2099-00")

    def test_both_regimes_present(self):
        cfg = load_slab_config(AY)
        assert "old" in cfg["regimes"]
        assert "new" in cfg["regimes"]


# ─────────────────────────────────────────────────────────────────────────────
# New regime — AY2025-26
# ─────────────────────────────────────────────────────────────────────────────

class TestNewRegimeAY2025:
    """
    New regime slabs AY2025-26:
      0 – 3L:   0%
      3 – 7L:   5%
      7 – 10L:  10%
      10 – 12L: 15%
      12 – 15L: 20%
      >15L:     30%
    Standard deduction (handled by regime_comparator, not slabs.py):
    87A rebate: full if income <= 7L, max ₹25,000.
    """

    def test_zero_income(self):
        r = compute_slab_tax(0, Regime.NEW, AY)
        assert r.total_tax == 0
        assert r.tax_before_rebate == 0

    def test_exactly_at_3l_boundary(self):
        # ₹3,00,000 — entirely in 0% band
        r = compute_slab_tax(300_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 0
        assert r.total_tax == 0

    def test_income_500000_new(self):
        # ₹5L: 0 on first 3L + 5% on 2L = 10,000; rebate 10,000 (<=25k, income<=7L)
        r = compute_slab_tax(500_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 10_000
        assert r.rebate_87a == 10_000
        assert r.tax_after_rebate == 0
        assert r.cess == 0
        assert r.total_tax == 0

    def test_income_700000_new(self):
        # ₹7L: 0 on 3L + 5% on 4L = 20,000; rebate = min(20000, 25000) = 20000; total = 0
        r = compute_slab_tax(700_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 20_000
        assert r.rebate_87a == 20_000
        assert r.total_tax == 0

    def test_income_just_over_7l_rebate_cliff(self):
        # ₹7,00,001: income exceeds 7L limit → no rebate
        r = compute_slab_tax(700_001, Regime.NEW, AY)
        assert r.rebate_87a == 0
        # tax = 20,000 + 0.10 * 1 = 20,000.1 ~ 20,000
        assert r.tax_before_rebate > 0

    def test_income_1000000_new(self):
        # ₹10L: 0+5%*4L+10%*3L = 0+20000+30000 = 50000; no rebate; cess 4%
        r = compute_slab_tax(1_000_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 50_000
        assert r.rebate_87a == 0
        assert r.surcharge == 0
        assert r.cess == round(50_000 * 0.04)
        assert r.total_tax == 50_000 + round(50_000 * 0.04)

    def test_income_1200000_new(self):
        # ₹12L: 50000 (from 10L) + 15% on 2L = 50000+30000 = 80000; cess 3200
        r = compute_slab_tax(1_200_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 80_000
        assert r.cess == 3_200
        assert r.total_tax == 83_200

    def test_income_1500000_new(self):
        # ₹15L: 80000 + 20% on 3L = 80000+60000 = 140000; cess 5600; total 145600
        r = compute_slab_tax(1_500_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 140_000
        assert r.cess == 5_600
        assert r.total_tax == 145_600

    def test_income_2000000_new(self):
        # ₹20L: 140000 + 30% on 5L = 140000+150000 = 290000; cess 11600; total 301600
        r = compute_slab_tax(2_000_000, Regime.NEW, AY)
        assert r.tax_before_rebate == 290_000
        assert r.cess == round(290_000 * 0.04)
        assert r.total_tax == 290_000 + round(290_000 * 0.04)

    def test_rules_applied_fields(self):
        r = compute_slab_tax(500_000, Regime.NEW, AY)
        assert any("slab:new" in rule for rule in r.rules_applied)
        assert any("87A" in rule for rule in r.rules_applied)


# ─────────────────────────────────────────────────────────────────────────────
# Old regime — AY2025-26
# ─────────────────────────────────────────────────────────────────────────────

class TestOldRegimeAY2025:
    """
    Old regime slabs AY2025-26 (below_60):
      0 – 2.5L: 0%
      2.5 – 5L: 5%
      5 – 10L: 20%
      >10L:    30%
    87A rebate: full if income <= 5L, max ₹12,500.
    """

    def test_zero_income(self):
        r = compute_slab_tax(0, Regime.OLD, AY)
        assert r.total_tax == 0

    def test_income_250000_old(self):
        r = compute_slab_tax(250_000, Regime.OLD, AY)
        assert r.tax_before_rebate == 0

    def test_income_400000_old(self):
        # 5% on (400000-250000) = 5% on 150000 = 7500; rebate = 7500 (income<=5L)
        r = compute_slab_tax(400_000, Regime.OLD, AY)
        assert r.tax_before_rebate == 7_500
        assert r.rebate_87a == 7_500
        assert r.total_tax == 0

    def test_income_500000_old(self):
        # 5% on 250000 = 12500; rebate = 12500; total = 0
        r = compute_slab_tax(500_000, Regime.OLD, AY)
        assert r.tax_before_rebate == 12_500
        assert r.rebate_87a == 12_500
        assert r.total_tax == 0

    def test_income_500001_old_no_rebate(self):
        # income > 5L → no rebate; tax = 12500 + 30% of 1 ~ 12500
        r = compute_slab_tax(500_001, Regime.OLD, AY)
        assert r.rebate_87a == 0

    def test_income_1000000_old(self):
        # 0 + 5%*250k + 20%*500k = 12500+100000 = 112500; cess 4500; total 117000
        r = compute_slab_tax(1_000_000, Regime.OLD, AY)
        assert r.tax_before_rebate == 112_500
        assert r.cess == 4_500
        assert r.total_tax == 117_000

    def test_income_1500000_old(self):
        # 112500 + 30%*500k = 112500+150000 = 262500; cess 10500; total 273000
        r = compute_slab_tax(1_500_000, Regime.OLD, AY)
        assert r.tax_before_rebate == 262_500
        assert r.cess == 10_500
        assert r.total_tax == 273_000


# ─────────────────────────────────────────────────────────────────────────────
# Senior citizen overrides (old regime)
# ─────────────────────────────────────────────────────────────────────────────

class TestSeniorCitizenSlabs:
    def test_senior_300000_tax_zero(self):
        # Senior citizen (60-80): 0% up to 3L; 300k in zero band
        r = compute_slab_tax(300_000, Regime.OLD, AY, age_category=AgeCategory.SENIOR_60_80)
        assert r.tax_before_rebate == 0

    def test_super_senior_500000_tax_zero(self):
        # Super senior (>=80): 0% up to 5L
        r = compute_slab_tax(500_000, Regime.OLD, AY, age_category=AgeCategory.SUPER_SENIOR_80)
        assert r.tax_before_rebate == 0

    def test_super_senior_600000(self):
        # Super senior: 0 + 20% on (600000-500000) = 20000; rebate not applicable (income>5L)
        r = compute_slab_tax(600_000, Regime.OLD, AY, age_category=AgeCategory.SUPER_SENIOR_80)
        assert r.tax_before_rebate == 20_000
        assert r.rebate_87a == 0

    def test_age_override_not_used_in_new_regime(self):
        # New regime has no age overrides — senior uses same slabs as below_60
        r_below = compute_slab_tax(500_000, Regime.NEW, AY, age_category=AgeCategory.BELOW_60)
        r_senior = compute_slab_tax(500_000, Regime.NEW, AY, age_category=AgeCategory.SENIOR_60_80)
        assert r_below.total_tax == r_senior.total_tax


# ─────────────────────────────────────────────────────────────────────────────
# Surcharge
# ─────────────────────────────────────────────────────────────────────────────

class TestSurcharge:
    def test_no_surcharge_below_50l(self):
        r = compute_slab_tax(4_999_999, Regime.NEW, AY)
        assert r.surcharge == 0

    def test_surcharge_triggered_at_50l(self):
        r = compute_slab_tax(5_000_001, Regime.NEW, AY)
        assert r.surcharge > 0

    def test_marginal_relief_constrains_surcharge(self):
        # Marginal relief: surcharge cannot push total tax above income - threshold
        r_just_below = compute_slab_tax(5_000_000, Regime.NEW, AY)
        r_just_above = compute_slab_tax(5_000_001, Regime.NEW, AY)
        # total tax should not jump by more than the extra ₹1 of income
        assert r_just_above.total_tax - r_just_below.total_tax <= 1


# ─────────────────────────────────────────────────────────────────────────────
# Cess
# ─────────────────────────────────────────────────────────────────────────────

class TestCess:
    def test_cess_is_4pct_of_tax_plus_surcharge(self):
        r = compute_slab_tax(1_200_000, Regime.NEW, AY)
        expected_cess = round((r.tax_after_rebate + r.surcharge) * 0.04)
        assert r.cess == expected_cess

    def test_cess_zero_when_no_tax(self):
        r = compute_slab_tax(700_000, Regime.NEW, AY)
        assert r.total_tax == 0
        assert r.cess == 0


# ─────────────────────────────────────────────────────────────────────────────
# AY2024-25 spot checks (different new-regime slabs)
# ─────────────────────────────────────────────────────────────────────────────

class TestAY2024Slabs:
    """
    New regime AY2024-25 slabs:
      0 – 3L: 0%
      3 – 6L: 5%
      6 – 9L: 10%
      9 – 12L: 15%
      12 – 15L: 20%
      >15L: 30%
    """

    def test_income_900000_new_ay2024(self):
        # 0 + 5%*3L + 10%*3L = 15000+30000 = 45000; no rebate; cess 1800; total 46800
        r = compute_slab_tax(900_000, Regime.NEW, AY2)
        assert r.tax_before_rebate == 45_000
        assert r.rebate_87a == 0
        assert r.total_tax == 45_000 + round(45_000 * 0.04)

    def test_income_700000_new_ay2024(self):
        # AY2024-25 new regime: 5% band is 3L-6L (not 3L-7L like AY2025-26)
        # Rs 7L: 5%*3L=15000 + 10%*1L=10000 = 25000; rebate=25000 (income<=7L); total 0
        r = compute_slab_tax(700_000, Regime.NEW, AY2)
        assert r.tax_before_rebate == 25_000
        assert r.rebate_87a == 25_000
        assert r.total_tax == 0


# ─────────────────────────────────────────────────────────────────────────────
# Edge cases
# ─────────────────────────────────────────────────────────────────────────────

class TestEdgeCases:
    def test_negative_income_raises(self):
        with pytest.raises(ValueError, match="taxable_income"):
            compute_slab_tax(-1, Regime.NEW, AY)

    def test_result_is_frozen(self):
        r = compute_slab_tax(1_000_000, Regime.NEW, AY)
        with pytest.raises(Exception):  # dataclass frozen=True
            r.total_tax = 0  # type: ignore

    def test_slab_breakdown_sum_equals_tax_before_rebate(self):
        r = compute_slab_tax(2_000_000, Regime.NEW, AY)
        band_sum = sum(b.tax_in_band for b in r.slab_breakdown)
        assert band_sum == r.tax_before_rebate
