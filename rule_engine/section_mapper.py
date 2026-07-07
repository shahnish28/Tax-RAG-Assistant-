"""
Bidirectional section-number mapper between Income-tax Act 1961 and 2025.

Public API
----------
map_section(section, *, from_act, to_act) -> str | None
applicable_act(assessment_year) -> str
all_mappings() -> list[dict]
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_MAP_PATH = Path(__file__).parent.parent / "data" / "raw" / "section_map.json"

# The 2025 Act is effective from AY2026-27
_2025_ACT_FROM_AY = "AY2026-27"


@lru_cache(maxsize=None)
def _load_map() -> dict:
    with _MAP_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def all_mappings() -> list[dict]:
    return _load_map()["mappings"]


def _build_lookup() -> tuple[dict[str, str], dict[str, str]]:
    """Build forward (1961->2025) and reverse (2025->1961) lookup dicts."""
    fwd: dict[str, str] = {}
    rev: dict[str, str] = {}
    for entry in all_mappings():
        s1961 = entry.get("section_1961", "")
        s2025 = entry.get("section_2025", "")
        if s1961 and s2025:
            fwd[s1961.upper()] = s2025
            rev[s2025.upper()] = s1961
        # Also register sub-section mappings
        for sub_1961, sub_2025 in entry.get("sub_sections", {}).items():
            fwd[sub_1961.upper()] = sub_2025
            rev[sub_2025.upper()] = sub_1961
    return fwd, rev


@lru_cache(maxsize=None)
def _get_lookups() -> tuple[dict[str, str], dict[str, str]]:
    return _build_lookup()


def map_section(section: str, *, from_act: str, to_act: str) -> str | None:
    """
    Map a section number from one Act to the other.

    Parameters
    ----------
    section : str
        Section number, e.g. "80C", "80CCD(1B)", "123"
    from_act : str
        "1961" or "2025"
    to_act : str
        "1961" or "2025"

    Returns
    -------
    str | None
        Mapped section number, or None if no mapping exists.
    """
    if from_act == to_act:
        return section

    fwd, rev = _get_lookups()
    key = section.upper().replace(" ", "")

    if from_act == "1961" and to_act == "2025":
        return fwd.get(key)
    elif from_act == "2025" and to_act == "1961":
        return rev.get(key)
    else:
        raise ValueError(f"Invalid act versions: from_act={from_act!r}, to_act={to_act!r}")


def applicable_act(assessment_year: str) -> str:
    """
    Return which Act applies for the given assessment year.

    The 2025 Act is effective from AY2026-27 onward.
    """
    # Compare as strings: "AY2026-27" <= ay means 2025 Act
    # AY format: "AYyyyy-yy"
    if not assessment_year.startswith("AY") or len(assessment_year) < 7:
        raise ValueError(
            f"assessment_year must start with 'AY' and follow 'AYyyyy-yy' format, "
            f"got: {assessment_year!r}"
        )
    try:
        year_part = int(assessment_year[2:6])  # e.g. 2026 from "AY2026-27"
    except (ValueError, IndexError):
        raise ValueError(f"Unexpected assessment_year format: {assessment_year!r}")

    threshold_year = int(_2025_ACT_FROM_AY[2:6])  # 2026
    return "2025" if year_part >= threshold_year else "1961"
