"""
Section-aware chunker with contextual prefix injection.

Design decisions (per the architecture):
- One section or sub-section per chunk (never split a cap from its eligibility conditions)
- Contextual prefix prepended to embed_text only; raw text stored separately for display
- Every chunk validated against ChunkMetadata schema before output
- Chunk ID format: "{act_version}:{section_number}:{sub_id}"

Usage:
    from ingestion.chunk import build_chunks
    chunks = build_chunks(sections)
"""
from __future__ import annotations

import re
import sys
import tiktoken
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.schemas import ChunkMetadata
from ingestion.parse_act import ParsedSection
from rule_engine.section_mapper import map_section

# Use cl100k_base tokenizer (close to BGE tokenizer counts)
_tokenizer = tiktoken.get_encoding("cl100k_base")

_MAX_CHUNK_TOKENS = 512   # BGE context window guard (model max is 512 tokens)


def _contextual_prefix(s: ParsedSection) -> str:
    """
    Build the contextual prefix string prepended before embedding.
    Pattern: "{act_version} | {chapter_title} | {section_number} {section_heading}"
    """
    return (
        f"Income Tax Act {s.act_version} | "
        f"{s.chapter_title} | "
        f"Section {s.section_number}: {s.section_heading}"
    )


def _make_chunk_id(section_number: str, act_version: str, sub_id: int = 0) -> str:
    """Stable unique chunk ID."""
    safe_sec = re.sub(r"[^a-zA-Z0-9()\-_/]", "_", section_number)
    return f"{act_version}:{safe_sec}:{sub_id}"


def _count_tokens(text: str) -> int:
    return len(_tokenizer.encode(text))


def _split_long_text(text: str, max_tokens: int = _MAX_CHUNK_TOKENS) -> list[str]:
    """
    Split text into sub-chunks if it exceeds max_tokens.
    Splits on paragraph boundaries (double newline) to avoid cutting a rule from its condition.
    """
    tokens = _count_tokens(text)
    if tokens <= max_tokens:
        return [text]

    # Split on double newlines (paragraph breaks)
    paragraphs = text.split("\n\n")
    chunks: list[str] = []
    current_parts: list[str] = []
    current_tokens = 0

    for para in paragraphs:
        para_tokens = _count_tokens(para)
        if current_tokens + para_tokens > max_tokens and current_parts:
            chunks.append("\n\n".join(current_parts))
            current_parts = [para]
            current_tokens = para_tokens
        else:
            current_parts.append(para)
            current_tokens += para_tokens

    if current_parts:
        chunks.append("\n\n".join(current_parts))

    return chunks or [text]


def build_chunks(sections: list[ParsedSection]) -> list[ChunkMetadata]:
    """
    Build and validate ChunkMetadata objects from ParsedSection list.

    Each section becomes one or more chunks. Sub-chunks are numbered with sub_id.
    Every chunk is validated against the ChunkMetadata pydantic model.
    Raises ValueError if any chunk fails schema validation.
    """
    chunks: list[ChunkMetadata] = []
    errors: list[str] = []

    for section in sections:
        prefix = _contextual_prefix(section)

        # Look up mapped section in the other Act
        try:
            from_act = section.act_version
            to_act = "2025" if from_act == "1961" else "1961"
            mapped = map_section(section.section_number, from_act=from_act, to_act=to_act)
        except Exception:
            mapped = None

        sub_texts = _split_long_text(section.text)

        for sub_id, sub_text in enumerate(sub_texts):
            embed_text = f"{prefix}\n\n{sub_text}"
            token_count = _count_tokens(embed_text)

            chunk_id = _make_chunk_id(section.section_number, section.act_version, sub_id)

            raw_metadata = {
                "chunk_id": chunk_id,
                "text": sub_text,
                "embed_text": embed_text,
                "section_number": section.section_number,
                "section_heading": section.section_heading,
                "chapter": section.chapter,
                "chapter_title": section.chapter_title,
                "act_version": section.act_version,
                "mapped_section": mapped,
                "regime_applicability": section.regime_applicability,
                "assessment_year": section.assessment_year,
                "effective_date": section.effective_date,
                "superseded_by": section.superseded_by,
                "source_url": section.source_url,
                "chunk_type": section.chunk_type,
                "tokens": token_count,
            }

            try:
                chunk = ChunkMetadata.model_validate(raw_metadata)
                chunks.append(chunk)
            except Exception as exc:
                errors.append(f"Chunk {chunk_id}: {exc}")

    if errors:
        error_msg = "\n".join(errors)
        raise ValueError(
            f"Schema validation failed for {len(errors)} chunk(s):\n{error_msg}"
        )

    return chunks


def validate_chunks(chunks: list[ChunkMetadata]) -> dict:
    """Return a summary report of chunk stats and any issues."""
    total = len(chunks)
    missing_required: list[str] = []
    by_type: dict[str, int] = {}
    token_counts: list[int] = []

    for c in chunks:
        # Check required non-None fields
        if not c.chunk_id or not c.text or not c.section_number:
            missing_required.append(c.chunk_id)
        by_type[c.chunk_type] = by_type.get(c.chunk_type, 0) + 1
        token_counts.append(c.tokens)

    return {
        "total_chunks": total,
        "by_type": by_type,
        "missing_required_fields": len(missing_required),
        "avg_tokens": round(sum(token_counts) / max(total, 1)),
        "max_tokens": max(token_counts, default=0),
        "min_tokens": min(token_counts, default=0),
    }
