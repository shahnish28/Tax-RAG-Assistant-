"""
Citation validator — the code-level guard against LLM-generated numbers.

WHAT IT CHECKS
--------------
1. Every rupee amount / percentage in the answer must trace to either:
   (a) a retrieved chunk's text, OR
   (b) a field in the rule-engine result dict.
   If a number has no source → the answer is rejected.

2. Every inline section citation [Section X] must correspond to a retrieved
   chunk section_number. Ungrounded section citations are flagged (warning, not
   hard reject — the LLM may legitimately mention a section that wasn't the
   top retrieved chunk but is in the system prompt context).

This is a CODE constraint, not just a prompt instruction. It runs even when
the prompt behaves perfectly.

Public API
----------
validate(answer, chunks, rule_engine_result) -> ValidationResult
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field


@dataclass
class ValidationResult:
    valid: bool
    ungrounded_numbers: list[str]        # numbers with no source
    grounded_numbers: list[str]          # numbers successfully traced
    ungrounded_citations: list[str]      # section citations not in retrieved chunks
    grounded_citations: list[str]        # section citations found in retrieved chunks
    rejection_reason: str | None         # None if valid


# Regex to extract Indian-style rupee / lakh / crore amounts and percentages
_MONEY_PAT = re.compile(
    r"""
    (?:
        # Rs 1,50,000 / Rs. 50000 / Rs 1.5 lakh / Rs 75k
        (?:Rs\.?\s*|₹\s*)
        [\d,]+(?:\.\d+)?\s*(?:lakh|crore|L|cr)?
        |
        # Standalone lakh/crore amounts: 1.5 lakh, 2 crore
        [\d,]+(?:\.\d+)?\s+(?:lakh|crore)\b
        |
        # Percentages: 20%, 4%, 10.5%
        [\d]+(?:\.\d+)?\s*%
        |
        # Large bare numbers (potential rupee figures): 150000, 12500
        \b(?:\d{5,})\b
    )
    """,
    re.VERBOSE | re.IGNORECASE,
)

_SECTION_CITE_PAT = re.compile(
    r"\[Section\s+([\w\d\(\)\-/]+)\]",
    re.IGNORECASE,
)

# Numbers that are universally "safe" because they appear in the system prompt
# or are otherwise non-controversial (AY years, section numbers)
_SAFE_NUMBERS = {
    "4",        # cess is always 4%
    "4%",
    "100",
    "0",
}


def _normalise_amount(s: str) -> str:
    """Normalise a money/percentage string for fuzzy matching."""
    return re.sub(r"[\s,Rs.₹]", "", s).lower()


def _rule_engine_numbers(re_result: dict | None) -> set[str]:
    """Extract all numeric strings from the rule-engine result."""
    if re_result is None:
        return set()
    raw = json.dumps(re_result)
    # Extract all numbers from the JSON dump
    nums: set[str] = set()
    for m in re.finditer(r"\b\d[\d,]*(?:\.\d+)?\b", raw):
        nums.add(_normalise_amount(m.group()))
    return nums


def _chunk_numbers(chunk_texts: list[str]) -> set[str]:
    """Extract all numeric strings from retrieved chunk texts."""
    nums: set[str] = set()
    for text in chunk_texts:
        for m in _MONEY_PAT.finditer(text):
            nums.add(_normalise_amount(m.group()))
    return nums


def validate(
    answer: str,
    chunk_texts: list[str],
    chunk_section_numbers: list[str],
    rule_engine_result: dict | None = None,
) -> ValidationResult:
    """
    Validate that all numbers in the answer are grounded.

    Parameters
    ----------
    answer : str
    chunk_texts : list[str]     Raw text of each retrieved chunk.
    chunk_section_numbers : list[str]   Section numbers of retrieved chunks.
    rule_engine_result : dict | None

    Returns
    -------
    ValidationResult  valid=True if no ungrounded numbers; valid=False otherwise.
    """
    # Build source sets
    re_nums = _rule_engine_numbers(rule_engine_result)
    chunk_nums = _chunk_numbers(chunk_texts)
    all_source_nums = re_nums | chunk_nums

    # --- 1. Check numbers in the answer ---
    answer_numbers = _MONEY_PAT.findall(answer)
    ungrounded: list[str] = []
    grounded: list[str] = []

    for raw_num in answer_numbers:
        norm = _normalise_amount(raw_num)
        if not norm or norm in _SAFE_NUMBERS:
            continue
        # Check if this number (or a containing/contained value) is in sources
        found = any(norm in src or src in norm for src in all_source_nums)
        if found:
            grounded.append(raw_num.strip())
        else:
            ungrounded.append(raw_num.strip())

    # --- 2. Check section citations ---
    cited_sections = _SECTION_CITE_PAT.findall(answer)
    norm_chunk_secs = {s.upper().replace(" ", "") for s in chunk_section_numbers}

    ungrounded_cits: list[str] = []
    grounded_cits: list[str] = []

    for sec in cited_sections:
        norm_sec = sec.upper().replace(" ", "").replace("(", "").replace(")", "")
        found = any(
            norm_sec in ns.replace("(", "").replace(")", "") or
            ns.replace("(", "").replace(")", "") in norm_sec
            for ns in norm_chunk_secs
        )
        if found:
            grounded_cits.append(sec)
        else:
            ungrounded_cits.append(sec)  # warning only

    valid = len(ungrounded) == 0
    reason: str | None = None
    if not valid:
        reason = (
            f"Answer contains {len(ungrounded)} ungrounded number(s): "
            f"{ungrounded}. These figures are not traceable to any retrieved "
            f"chunk or rule-engine result."
        )

    return ValidationResult(
        valid=valid,
        ungrounded_numbers=ungrounded,
        grounded_numbers=grounded,
        ungrounded_citations=ungrounded_cits,
        grounded_citations=grounded_cits,
        rejection_reason=reason,
    )
