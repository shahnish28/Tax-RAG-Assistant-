"""
Deterministic deduction calculator.

Validates each claimed deduction against its individual cap, enforces the 80CCE
combined ceiling, and filters out deductions not permitted under the new regime.

Public API
----------
compute_deductions(gross_total_income, claimed, regime, assessment_year) -> DeductionResult
"""
from __future__ import annotations

from .models import DeductionResult, Regime
from .slabs import load_slab_config

# Sections allowed under the new regime (from config or hard-list)
_NEW_REGIME_ALWAYS_ALLOWED = {
    "80CCD_2",
    "standard_deduction_salary",
    "transport_allowance_disability",
    "employer_professional_tax",
}

# Sections that make up the 80CCE combined ceiling
_80CCE_MEMBERS = {"80C", "80CCC", "80CCD_1"}
_80CCE_CAP = 150_000


def _get_section_cap(section: str, caps_config: dict) -> int | None:
    """Return the numeric cap for a section, or None if uncapped."""
    entry = caps_config.get(section, {})
    return entry.get("cap")  # None if absent or null in JSON


def compute_deductions(
    gross_total_income: int,
    claimed: dict[str, int],
    regime: Regime,
    assessment_year: str,
) -> DeductionResult:
    """
    Compute allowable deductions and net taxable income.

    Parameters
    ----------
    gross_total_income : int
        Income before any Chapter VI-A deductions (rupees).
    claimed : dict[str, int]
        Map of section key to claimed amount in rupees.
        Section keys: "80C", "80CCD_1B", "80D", "home_loan_interest_24b", etc.
    regime : Regime
    assessment_year : str

    Returns
    -------
    DeductionResult
    """
    if gross_total_income < 0:
        raise ValueError("gross_total_income must be >= 0")

    config = load_slab_config(assessment_year)
    caps_config: dict = config.get("deduction_caps", {})

    # Determine which sections are allowed in this regime
    if regime == Regime.NEW:
        regime_config = config["regimes"]["new"]
        new_allowed_set = set(regime_config.get("allowed_deductions", [])) | _NEW_REGIME_ALWAYS_ALLOWED
    else:
        new_allowed_set = None  # old regime: all sections potentially allowed

    allowed: dict[str, int] = {}
    cap_violations: list[str] = []
    disallowed_under_new: list[str] = []
    rules: list[str] = []

    # Step 1: Apply individual caps and regime filter
    for section, claimed_amount in claimed.items():
        if claimed_amount <= 0:
            continue

        # Check regime eligibility
        if regime == Regime.NEW and new_allowed_set is not None:
            if section not in new_allowed_set:
                disallowed_under_new.append(section)
                continue

        cap = _get_section_cap(section, caps_config)
        if cap is not None and claimed_amount > cap:
            cap_violations.append(
                f"{section}: claimed {claimed_amount:,} > individual cap {cap:,}"
            )
            allowed[section] = cap
        else:
            allowed[section] = claimed_amount

        rules.append(f"deduction:{section}:{assessment_year}")

    # Step 2: Apply 80CCE combined ceiling (old regime only — or if 80CCD_1 allowed in new)
    eighty_cce_sections_present = {s for s in allowed if s in _80CCE_MEMBERS}
    if eighty_cce_sections_present:
        combined = sum(allowed[s] for s in eighty_cce_sections_present)
        if combined > _80CCE_CAP:
            excess = combined - _80CCE_CAP
            cap_violations.append(
                f"80CCE combined ceiling: {'+'.join(sorted(eighty_cce_sections_present))} "
                f"= {combined:,} > cap {_80CCE_CAP:,} (excess {excess:,} disallowed)"
            )
            # Reduce proportionally across 80CCE members
            for s in sorted(eighty_cce_sections_present):
                share = allowed[s] / combined
                allowed[s] = round(allowed[s] - excess * share)
            rules.append(f"cap:80CCE:{assessment_year}")

    total_allowed = sum(allowed.values())
    # Deductions cannot exceed gross income
    total_allowed = min(total_allowed, gross_total_income)
    net_taxable = gross_total_income - total_allowed

    return DeductionResult(
        gross_total_income=gross_total_income,
        claimed=dict(claimed),
        allowed=allowed,
        total_allowed=total_allowed,
        net_taxable_income=max(0, net_taxable),
        cap_violations=tuple(cap_violations),
        disallowed_under_new=tuple(disallowed_under_new),
        rules_applied=tuple(rules),
    )
