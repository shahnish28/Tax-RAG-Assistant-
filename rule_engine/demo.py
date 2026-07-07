"""
python -m rule_engine.demo

Prints a worked old-vs-new regime comparison for a sample salaried taxpayer to
verify that all rule-engine components are wired correctly.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Allow running as a script without installing the package
sys.path.insert(0, str(Path(__file__).parent.parent))

from rule_engine.models import AgeCategory
from rule_engine.regime_comparator import compare_regimes
from rule_engine.section_mapper import applicable_act, map_section


def _fmt(n: int) -> str:
    # Use ASCII Rs. when the terminal can't handle the rupee sign
    import sys
    try:
        symbol = "₹"
        symbol.encode(sys.stdout.encoding or "utf-8")
    except (UnicodeEncodeError, LookupError):
        symbol = "Rs."
    return f"{symbol}{n:,.0f}"


def main() -> None:
    try:
        from rich.console import Console
        from rich.table import Table
        console = Console()
        use_rich = True
    except ImportError:
        console = None
        use_rich = False

    print("\n" + "=" * 65)
    print("  INDIA INCOME TAX — RULE ENGINE DEMO")
    print("=" * 65)

    # Sample taxpayer profile
    gross_income = 1_500_000   # ₹15 lakh gross salary
    ay = "AY2025-26"
    claimed = {
        "80C":      150_000,   # ELSS / PPF / etc.
        "80CCD_1B":  50_000,   # extra NPS
        "80D":       25_000,   # health insurance
    }
    age_cat = AgeCategory.BELOW_60

    print(f"\nTaxpayer profile:")
    print(f"  Gross income  : {_fmt(gross_income)}")
    print(f"  AY            : {ay}")
    print(f"  Claimed       : {', '.join(f'{k}={_fmt(v)}' for k, v in claimed.items())}")
    print(f"  Age category  : {age_cat.value}")
    print()

    cmp = compare_regimes(gross_income, claimed, ay, age_category=age_cat)

    print(f"  OLD regime tax  : {_fmt(cmp.old.total_tax)}")
    print(f"    Taxable income: {_fmt(cmp.old.taxable_income)}")
    print(f"    Tax on slabs  : {_fmt(cmp.old.tax_before_rebate)}")
    print(f"    87A rebate    : {_fmt(cmp.old.rebate_87a)}")
    print(f"    Surcharge     : {_fmt(cmp.old.surcharge)}")
    print(f"    Cess (4%)     : {_fmt(cmp.old.cess)}")
    print()
    print(f"  NEW regime tax  : {_fmt(cmp.new.total_tax)}")
    print(f"    Taxable income: {_fmt(cmp.new.taxable_income)}")
    print(f"    Tax on slabs  : {_fmt(cmp.new.tax_before_rebate)}")
    print(f"    87A rebate    : {_fmt(cmp.new.rebate_87a)}")
    print(f"    Surcharge     : {_fmt(cmp.new.surcharge)}")
    print(f"    Cess (4%)     : {_fmt(cmp.new.cess)}")
    print()
    print(f"  ► Lower regime  : {cmp.lower_regime.value.upper()}")
    print(f"  ► Tax saving    : {_fmt(cmp.tax_saving)}")

    # Section mapper demo
    print()
    print("Section mapping demo (1961 → 2025):")
    for sec in ["80C", "80CCD", "80D", "87A", "24"]:
        mapped = map_section(sec, from_act="1961", to_act="2025")
        print(f"  {sec:10s} → {mapped or '(no mapping)'}")

    act = applicable_act(ay)
    print(f"\n  Applicable act for {ay}: Income-tax Act {act}")

    # AY2026-27 — should switch to 2025 Act
    ay_new = "AY2026-27"
    act_new = applicable_act(ay_new)
    print(f"  Applicable act for {ay_new}: Income-tax Act {act_new}")

    print("\n" + "=" * 65)
    print("  All rule-engine modules operational.")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
