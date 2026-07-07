"""Data models for the rule engine — pure dataclasses, no I/O."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Regime(str, Enum):
    OLD = "old"
    NEW = "new"


class AgeCategory(str, Enum):
    BELOW_60 = "below_60"
    SENIOR_60_80 = "senior_60_80"       # >= 60 and < 80
    SUPER_SENIOR_80 = "super_senior_80"  # >= 80


@dataclass(frozen=True)
class SlabBand:
    """Tax computed for a single slab band."""
    lower: int
    upper: int | None          # None = open-ended top band
    rate: float                # 0.0 – 0.30
    taxable_in_band: int       # income falling in this band
    tax_in_band: int           # = round(taxable_in_band * rate)


@dataclass(frozen=True)
class SlabResult:
    gross_income: int
    taxable_income: int        # after deductions passed in from caller
    regime: Regime
    assessment_year: str
    age_category: AgeCategory

    # Step-by-step computation
    slab_breakdown: tuple[SlabBand, ...]
    tax_before_rebate: int
    rebate_87a: int
    tax_after_rebate: int
    surcharge: int
    cess: int                  # 4 % of (tax_after_rebate + surcharge)
    total_tax: int             # = tax_after_rebate + surcharge + cess

    # Audit trail — human-readable rule IDs for citation
    rules_applied: tuple[str, ...]


@dataclass(frozen=True)
class DeductionResult:
    gross_total_income: int
    claimed: dict[str, int]    # section -> claimed amount
    allowed: dict[str, int]    # section -> allowed (post-cap) amount
    total_allowed: int
    net_taxable_income: int    # gross_total_income - total_allowed
    cap_violations: tuple[str, ...]   # e.g. "80C: claimed 200000 > cap 150000"
    disallowed_under_new: tuple[str, ...]  # sections not permitted in new regime
    rules_applied: tuple[str, ...]


@dataclass(frozen=True)
class RegimeComparison:
    old: SlabResult
    new: SlabResult
    lower_regime: Regime
    tax_saving: int            # positive = amount saved by choosing lower_regime
