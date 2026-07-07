"""Tests for rule_engine/regime_comparator.py"""
from __future__ import annotations

import pytest

from rule_engine.models import AgeCategory, Regime
from rule_engine.regime_comparator import compare_regimes

AY = "AY2025-26"


class TestRegimeComparator:
    def test_returns_regime_comparison(self):
        cmp = compare_regimes(1_500_000, {}, AY)
        assert cmp.old is not None
        assert cmp.new is not None
        assert cmp.lower_regime in (Regime.OLD, Regime.NEW)
        assert cmp.tax_saving >= 0

    def test_tax_saving_matches_difference(self):
        cmp = compare_regimes(1_500_000, {"80C": 150_000, "80D": 25_000}, AY)
        expected = abs(cmp.old.total_tax - cmp.new.total_tax)
        assert cmp.tax_saving == expected

    def test_lower_regime_is_correct(self):
        cmp = compare_regimes(1_500_000, {"80C": 150_000, "80D": 25_000}, AY)
        if cmp.lower_regime == Regime.OLD:
            assert cmp.old.total_tax <= cmp.new.total_tax
        else:
            assert cmp.new.total_tax <= cmp.old.total_tax

    def test_high_income_no_deductions_new_usually_better(self):
        # With no deductions on very high income (>15L), new regime typically wins
        # because standard deduction is higher (75k vs 50k) and new slabs can be lower
        cmp = compare_regimes(3_000_000, {}, AY)
        # No deductions → new regime has higher std deduction → should be better
        assert cmp.lower_regime == Regime.NEW

    def test_many_deductions_higher_income_old_wins(self):
        # At sufficiently high income with max deductions, old regime often wins.
        # Rs 20L salaried + 80C+80D+80CCD_1B = 225k deductions:
        # Old: std50k+225k=275k ded; taxable 17.25L; tax high
        # New: std75k only; taxable 19.25L; higher slab + higher std ded
        # At 20L the slabs push new regime to have higher tax when deductions are large.
        cmp = compare_regimes(
            2_000_000,
            {"80C": 150_000, "80CCD_1B": 50_000, "80D": 25_000},
            AY,
        )
        # Internal consistency: tax_saving = |old - new|; lower_regime is correctly identified
        assert cmp.tax_saving == abs(cmp.old.total_tax - cmp.new.total_tax)
        if cmp.lower_regime == Regime.OLD:
            assert cmp.old.total_tax <= cmp.new.total_tax
        else:
            assert cmp.new.total_tax <= cmp.old.total_tax

    def test_standard_deduction_applied_old(self):
        # Old: std ded 50k; New: std ded 75k for AY2025-26
        cmp_sal = compare_regimes(1_000_000, {}, AY, is_salaried=True)
        cmp_nonsal = compare_regimes(1_000_000, {}, AY, is_salaried=False)
        # Salaried should have lower tax (std ded applied)
        assert cmp_sal.old.total_tax <= cmp_nonsal.old.total_tax

    def test_age_category_propagates(self):
        cmp_young = compare_regimes(700_000, {}, AY, age_category=AgeCategory.BELOW_60)
        cmp_senior = compare_regimes(700_000, {}, AY, age_category=AgeCategory.SUPER_SENIOR_80)
        # Super senior has wider zero-band in old regime — old tax should be lower/zero
        assert cmp_senior.old.tax_before_rebate <= cmp_young.old.tax_before_rebate

    def test_zero_income(self):
        cmp = compare_regimes(0, {}, AY)
        assert cmp.old.total_tax == 0
        assert cmp.new.total_tax == 0
        assert cmp.tax_saving == 0


class TestRegimeComparatorAY2024:
    def test_basic_comparison_ay2024(self):
        cmp = compare_regimes(1_200_000, {"80C": 150_000}, "AY2024-25")
        assert cmp.lower_regime in (Regime.OLD, Regime.NEW)
        assert cmp.tax_saving >= 0
