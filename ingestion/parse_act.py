"""
Parse and structure Income-tax Act sections and FAQs from the static dataset.

Output: list of Section dicts, validated against the structure expected by chunk.py.
Writes processed JSON to data/processed/.

Usage:
    python -m ingestion.parse_act
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ingestion.data_sources import SECTIONS, FAQS

_PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"


@dataclass
class ParsedSection:
    section_number: str
    chapter: str
    chapter_title: str
    section_heading: str
    act_version: str
    regime_applicability: str
    chunk_type: str
    source_url: str
    text: str
    # Optional metadata
    assessment_year: str | None = None
    effective_date: str | None = None
    superseded_by: str | None = None
    faq_id: str | None = None    # only for FAQ entries


def _parse_section(raw: dict) -> ParsedSection:
    """Convert a raw dict from data_sources into a ParsedSection."""
    return ParsedSection(
        section_number=raw["section_number"],
        chapter=raw["chapter"],
        chapter_title=raw["chapter_title"],
        section_heading=raw["section_heading"],
        act_version=raw["act_version"],
        regime_applicability=raw["regime_applicability"],
        chunk_type=raw["chunk_type"],
        source_url=raw["source_url"],
        text=raw["text"],
        assessment_year=raw.get("assessment_year"),
        effective_date=raw.get("effective_date"),
        superseded_by=raw.get("superseded_by"),
        faq_id=None,
    )


def _parse_faq(raw: dict) -> ParsedSection:
    """Convert a FAQ dict into a ParsedSection (Q+A combined as text)."""
    combined_text = f"Q: {raw['question']}\n\nA: {raw['answer']}"
    topic_heading = f"FAQ: {raw['topic']} — {raw['question']}"
    return ParsedSection(
        section_number=f"FAQ/{raw['faq_id']}",
        chapter="FAQ",
        chapter_title="Official FAQs from incometax.gov.in",
        section_heading=topic_heading,
        act_version=raw.get("act_version", "1961"),
        regime_applicability=raw.get("regime_applicability", "both"),
        chunk_type="faq",
        source_url=raw["source_url"],
        text=combined_text,
        assessment_year=raw.get("assessment_year"),
        faq_id=raw["faq_id"],
    )


def load_all_sections() -> list[ParsedSection]:
    """Load and structure all Act sections + FAQs from static dataset."""
    results: list[ParsedSection] = []

    for raw in SECTIONS:
        try:
            results.append(_parse_section(raw))
        except KeyError as exc:
            print(f"[WARN] Skipping section {raw.get('section_number', '?')}: missing {exc}")

    for raw in FAQS:
        try:
            results.append(_parse_faq(raw))
        except KeyError as exc:
            print(f"[WARN] Skipping FAQ {raw.get('faq_id', '?')}: missing {exc}")

    return results


def save_processed(sections: list[ParsedSection]) -> Path:
    """Persist parsed sections to data/processed/sections.json."""
    _PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output_path = _PROCESSED_DIR / "sections.json"
    data = [asdict(s) for s in sections]
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    return output_path


def main() -> None:
    sections = load_all_sections()
    print(f"Parsed {len(sections)} sections/FAQs")

    # Summary by chunk_type
    by_type: dict[str, int] = {}
    for s in sections:
        by_type[s.chunk_type] = by_type.get(s.chunk_type, 0) + 1
    for k, v in sorted(by_type.items()):
        print(f"  {k:15s}: {v}")

    path = save_processed(sections)
    print(f"\nSaved to {path}")


if __name__ == "__main__":
    main()
