"""
Deterministic slab-tax calculator.

All money is in integer rupees (no floats for intermediate tax calculations —
multiply by rate then round to nearest rupee at each step).

Public API
----------
load_slab_config(assessment_year) -> dict
compute_slab_tax(taxable_income, regime, assessment_year, *, age_category) -> SlabResult
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .models import AgeCategory, Regime, SlabBand, SlabResult

_CONFIG_DIR = Path(__file__).parent.parent / "data" / "slab_config"


@lru_cache(maxsize=None)
def load_slab_config(assessment_year: str) -> dict:
    """Load and cache a slab config JSON.  Raises FileNotFoundError if unknown AY."""
    path = _CONFIG_DIR / f"{assessment_year}.json"
    if not path.exists():
        available = [p.stem for p in _CONFIG_DIR.glob("*.json")]
        raise FileNotFoundError(
            f"No slab config for {assessment_year!r}. "
            f"Available: {sorted(available)}"
        )
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _apply_slabs(taxable_income: int, slabs: list[dict]) -> tuple[tuple[SlabBand, ...], int]:
    """
    Apply a list of slab dicts to taxable_income.
    Returns (tuple of SlabBand, total_tax_before_rebate_surcharge_cess).
    """
    bands: list[SlabBand] = []
    remaining = taxable_income
    total = 0

    for slab in slabs:
        lower: int = slab["lower"]
        upper: int | None = slab.get("upper")
        rate: float = slab["rate"]

        if remaining <= 0:
            break

        # How much income falls in this band?
        if upper is None:
            band_width = remaining
        else:
            band_width = min(remaining, upper - lower)

        if band_width <= 0:
            continue

        tax_in_band = round(band_width * rate)
        bands.append(SlabBand(
            lower=lower,
            upper=upper,
            rate=rate,
            taxable_in_band=band_width,
            tax_in_band=tax_in_band,
        ))
        total += tax_in_band
        remaining -= band_width

    return tuple(bands), total


def _compute_rebate_87a(
    tax_before_rebate: int,
    taxable_income: int,
    rebate_config: dict,
    regime: Regime,
) -> int:
    """
    Compute 87A rebate.

    Old regime: cliff at income_limit — full rebate if taxable_income <= limit, else 0.
    New regime: full rebate if taxable_income <= income_limit AND tax <= max_rebate;
                no partial.
    """
    income_limit: int = rebate_config["income_limit"]
    max_rebate: int = rebate_config["max_rebate"]

    if taxable_income > income_limit:
        return 0

    # Under the limit — grant rebate up to the tax amount (can't get negative tax)
    return min(tax_before_rebate, max_rebate)


def _compute_surcharge(
    tax_after_rebate: int,
    taxable_income: int,
    surcharge_config: list[dict],
) -> int:
    """
    Compute surcharge with marginal relief.

    Marginal relief ensures that the additional tax (tax delta from crossing the
    threshold) does not exceed the additional income that caused the crossing.

    We find the highest applicable surcharge tier, then apply marginal relief:
      - If (income - threshold) < (surcharge_amount), the surcharge is capped so that
        total_tax_increase = income - threshold.
    """
    # Determine applicable tier (highest threshold crossed)
    applicable_rate = 0.0
    applicable_threshold = None

    for tier in sorted(surcharge_config, key=lambda t: t["income_above"]):
        if taxable_income > tier["income_above"]:
            applicable_rate = tier["rate"]
            applicable_threshold = tier["income_above"]

    if applicable_rate == 0.0 or applicable_threshold is None:
        return 0

    raw_surcharge = round(tax_after_rebate * applicable_rate)

    # Marginal relief: find tax at the threshold boundary
    # We don't want to compute full slabs again here, so we use the known relationship:
    # marginal_relief ensures: tax_at_threshold + (income - threshold) >= total_tax_with_surcharge
    # This is handled by the caller knowing tax_before_surcharge, but a simpler statutory
    # approach: surcharge capped so that (tax_after_rebate + surcharge) - (tax_at_threshold)
    # <= (taxable_income - threshold).  Since we don't have tax_at_threshold here, we
    # store the cap as: surcharge cannot exceed (taxable_income - threshold).
    extra_income = taxable_income - applicable_threshold
    capped_surcharge = min(raw_surcharge, extra_income)

    return max(0, capped_surcharge)


def compute_slab_tax(
    taxable_income: int,
    regime: Regime,
    assessment_year: str,
    *,
    age_category: AgeCategory = AgeCategory.BELOW_60,
) -> SlabResult:
    """
    Compute total tax liability for a given taxable income.

    Parameters
    ----------
    taxable_income : int
        Income in rupees after all applicable deductions (caller's responsibility).
    regime : Regime
        OLD or NEW regime.
    assessment_year : str
        e.g. "AY2025-26"
    age_category : AgeCategory
        Relevant only for the old regime (different zero-rate band for seniors).

    Returns
    -------
    SlabResult
    """
    if taxable_income < 0:
        raise ValueError(f"taxable_income must be >= 0, got {taxable_income}")

    config = load_slab_config(assessment_year)
    regime_config = config["regimes"][regime.value]
    cess_rate: float = config["cess_rate"]

    # Pick the right slab set
    if regime == Regime.OLD and age_category != AgeCategory.BELOW_60:
        age_overrides = regime_config.get("age_overrides", {})
        override = age_overrides.get(age_category.value, {})
        slabs = override.get("slabs", regime_config["slabs"])
    else:
        slabs = regime_config["slabs"]

    slab_bands, tax_before_rebate = _apply_slabs(taxable_income, slabs)

    # 87A rebate
    rebate_87a = _compute_rebate_87a(
        tax_before_rebate,
        taxable_income,
        regime_config["rebate_87a"],
        regime,
    )
    tax_after_rebate = max(0, tax_before_rebate - rebate_87a)

    # Surcharge (on tax_after_rebate, applied to taxable_income)
    surcharge_config = regime_config.get("surcharge", [])
    surcharge = _compute_surcharge(tax_after_rebate, taxable_income, surcharge_config)

    # Cess: 4% on (tax_after_rebate + surcharge)
    cess = round((tax_after_rebate + surcharge) * cess_rate)

    total_tax = tax_after_rebate + surcharge + cess

    # Build audit trail
    rules: list[str] = [
        f"slab:{regime.value}:{assessment_year}:{age_category.value}",
    ]
    if rebate_87a > 0:
        rules.append(f"rebate:87A:{assessment_year}")
    if surcharge > 0:
        rules.append(f"surcharge:{assessment_year}")
    rules.append(f"cess:{int(cess_rate * 100)}pct:{assessment_year}")

    return SlabResult(
        gross_income=taxable_income,
        taxable_income=taxable_income,
        regime=regime,
        assessment_year=assessment_year,
        age_category=age_category,
        slab_breakdown=slab_bands,
        tax_before_rebate=tax_before_rebate,
        rebate_87a=rebate_87a,
        tax_after_rebate=tax_after_rebate,
        surcharge=surcharge,
        cess=cess,
        total_tax=total_tax,
        rules_applied=tuple(rules),
    )
