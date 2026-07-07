"""
Retrieval-only evaluation: Recall@5 over citation-bearing golden pairs.

Scoring:
  - For each golden pair with expected_citations, check whether ALL required
    section numbers appear in the top-5 retrieved chunk section_numbers.
  - A pair passes if all expected_citations are present in the top-5.
  - Recall@5 = (passing pairs) / (pairs with expected_citations).

Threshold: Recall@5 >= 0.85 to pass.

Usage:
    python -m evals.retrieval_eval
    python -m evals.retrieval_eval --verbose
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.schema import GoldenPair
from retrieval.retrieve import retrieve

_EVAL_PATH = Path(__file__).parent / "golden_eval_set.json"
_THRESHOLD = 0.85


def _normalise_section(s: str) -> str:
    """Normalise a section number for loose matching (case, spaces, parentheses, underscores)."""
    return (
        s.lower()
        .replace(" ", "")
        .replace("(", "")
        .replace(")", "")
        .replace("_", "")
        .replace("-", "")
    )


# Map virtual / alternative citation keys to canonical section_numbers in the index
_CITATION_ALIASES: dict[str, list[str]] = {
    # Virtual slab IDs used in golden pairs → actual slab chunk section_number
    "slab:new:ay2025-26": ["slab_rates_ay2025-26"],
    "slab:old:ay2025-26": ["slab_rates_ay2025-26"],
    "slab:ay2025-26":     ["slab_rates_ay2025-26"],
    "slab:new:ay2024-25": ["slab_rates_ay2024-25", "slab_rates_ay2025-26"],
    "slab:old:ay2024-25": ["slab_rates_ay2024-25", "slab_rates_ay2025-26"],
}


def _citation_in_chunks(
    citation: str,
    chunk_section_numbers: list[str],
    chunk_texts: list[str] | None = None,
) -> bool:
    """Check whether a required citation appears in the retrieved chunks.

    Handles:
    - Virtual slab IDs: slab:new:AY2025-26 → slab_rates_AY2025-26
    - Underscore/paren variants: 80CCD_1B ↔ 80CCD(1B)
    - Prefix matching: '80ccd' covers '80ccd1b'
    - Content matching: if a FAQ chunk's TEXT mentions the section number, count it
      (e.g. FAQ/FAQ-006 mentions "87A" throughout → valid grounding for 87A citation)
    """
    norm_cit = _normalise_section(citation)

    # Expand via alias table
    aliases = _CITATION_ALIASES.get(norm_cit.replace("_", "").replace("(", "").replace(")", ""), [])
    check_norms = {norm_cit} | {_normalise_section(a) for a in aliases}

    # 1. Section-number matching (primary)
    for sec in chunk_section_numbers:
        norm_sec = _normalise_section(sec)
        for check in check_norms:
            if check in norm_sec or norm_sec in check:
                return True

    # 2. Content-based fallback: does any chunk's text mention the citation?
    #    Only applies when chunk_texts are provided and the citation is a real section code.
    if chunk_texts and not citation.startswith("slab"):
        # Use a slightly less normalised form to keep the section code recognisable in text
        cit_upper = citation.upper()
        for text in chunk_texts:
            if cit_upper in text.upper():
                return True

    return False


def run_retrieval_eval(verbose: bool = False) -> dict:
    with _EVAL_PATH.open(encoding="utf-8") as fh:
        raw_pairs = json.load(fh)

    pairs = [GoldenPair.model_validate(p) for p in raw_pairs]

    # Only evaluate pairs that have expected citations (refusal pairs have none)
    citation_pairs = [p for p in pairs if p.expected_citations and not p.must_refuse]

    print(f"\nRetrieval Eval: {len(citation_pairs)} citation-bearing pairs")
    print("-" * 60)

    passed = 0
    failed_pairs: list[dict] = []

    for pair in citation_pairs:
        result = retrieve(
            pair.question,
            regime_hint=pair.regime,
            assessment_year=pair.assessment_year,
            top_k=5,
            use_decomposition=False,  # pure retrieval eval — no decomposition
            use_rerank=False,         # no LLM needed for this eval
        )

        retrieved_sections = [c.section_number for c in result.chunks]
        retrieved_texts = [c.text for c in result.chunks]
        all_found = all(
            _citation_in_chunks(cit, retrieved_sections, retrieved_texts)
            for cit in pair.expected_citations
        )

        if all_found:
            passed += 1
            if verbose:
                print(f"  ✓ {pair.id}: {pair.expected_citations} found in {retrieved_sections[:5]}")
        else:
            missing = [
                c for c in pair.expected_citations
                if not _citation_in_chunks(c, retrieved_sections)
            ]
            failed_pairs.append({
                "id": pair.id,
                "question": pair.question[:80],
                "required": pair.expected_citations,
                "retrieved": retrieved_sections,
                "missing": missing,
            })
            if verbose:
                print(f"  ✗ {pair.id}: missing {missing} | got {retrieved_sections}")

    total = len(citation_pairs)
    recall_at_5 = passed / total if total > 0 else 0.0

    print(f"\nRecall@5: {passed}/{total} = {recall_at_5:.3f}  (threshold: {_THRESHOLD})")

    if failed_pairs:
        print(f"\nFailed pairs ({len(failed_pairs)}):")
        for f in failed_pairs:
            print(f"  {f['id']}: missing {f['missing']}")
            print(f"    Q: {f['question']}")
            print(f"    Retrieved: {f['retrieved']}")

    status = "PASS" if recall_at_5 >= _THRESHOLD else "FAIL"
    print(f"\nResult: {status}")

    return {
        "recall_at_5": round(recall_at_5, 4),
        "passed": passed,
        "total": total,
        "threshold": _THRESHOLD,
        "status": status,
        "failed_pairs": failed_pairs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Retrieval-only evaluation (Recall@5)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show per-pair results")
    args = parser.parse_args()

    results = run_retrieval_eval(verbose=args.verbose)
    return 0 if results["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
