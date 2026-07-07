"""
Regime comparator: runs old and new regime calculations side by side.

Public API
----------
compare_regimes(gross_total_income, claimed_deductions, assessment_year, *,
                age_category, standard_deduction_salary) -> RegimeComparison
"""
from __future__ import annotations

from .deductions import compute_deductions
from .models import AgeCategory, Regime, RegimeComparison
from .slabs import compute_slab_tax, load_slab_config


def compare_regimes(
    gross_total_income: int,
    claimed_deductions: dict[str, int],
    assessment_year: str,
    *,
    age_category: AgeCategory = AgeCategory.BELOW_60,
    is_salaried: bool = True,
) -> RegimeComparison:
    """
    Compare old vs new regime tax liability for a given income profile.

    Parameters
    ----------
    gross_total_income : int
        Gross total income in rupees BEFORE standard deduction and Chapter VI-A deductions.
    claimed_deductions : dict[str, int]
        Chapter VI-A deductions to claim under the old regime. The standard deduction
        is handled automatically based on is_salaried.
    assessment_year : str
    age_category : AgeCategory
    is_salaried : bool
        Whether the taxpayer has salary income. Controls standard deduction eligibility.

    Returns
    -------
    RegimeComparison
    """
    config = load_slab_config(assessment_year)

    # ── OLD regime ────────────────────────────────────────────────────────────
    old_regime_cfg = config["regimes"]["old"]
    old_std_ded = old_regime_cfg.get("standard_deduction_salary", 0) if is_salaried else 0

    # Apply standard deduction first (it's not a Chapter VI-A deduction, so compute
    # the taxable income base before passing to compute_deductions)
    old_income_after_std = max(0, gross_total_income - old_std_ded)

    old_ded_result = compute_deductions(
        old_income_after_std,
        claimed_deductions,
        Regime.OLD,
        assessment_year,
    )
    old_taxable = old_ded_result.net_taxable_income

    old_slab_result = compute_slab_tax(
        old_taxable,
        Regime.OLD,
        assessment_year,
        age_category=age_category,
    )

    # ── NEW regime ────────────────────────────────────────────────────────────
    new_regime_cfg = config["regimes"]["new"]
    new_std_ded = new_regime_cfg.get("standard_deduction_salary", 0) if is_salaried else 0

    new_income_after_std = max(0, gross_total_income - new_std_ded)

    # New regime — compute_deductions will filter out disallowed sections
    new_ded_result = compute_deductions(
        new_income_after_std,
        claimed_deductions,
        Regime.NEW,
        assessment_year,
    )
    new_taxable = new_ded_result.net_taxable_income

    new_slab_result = compute_slab_tax(
        new_taxable,
        Regime.NEW,
        assessment_year,
        age_category=age_category,
    )

    # ── Comparison ────────────────────────────────────────────────────────────
    if old_slab_result.total_tax <= new_slab_result.total_tax:
        lower_regime = Regime.OLD
        tax_saving = new_slab_result.total_tax - old_slab_result.total_tax
    else:
        lower_regime = Regime.NEW
        tax_saving = old_slab_result.total_tax - new_slab_result.total_tax

    return RegimeComparison(
        old=old_slab_result,
        new=new_slab_result,
        lower_regime=lower_regime,
        tax_saving=tax_saving,
    )
