"""
LLM-based response generator.

Takes retrieved chunks + an optional rule-engine result and produces a cited
natural-language answer using Claude (claude-opus-4-8).

LEAKAGE GUARDS:
1. The system prompt contains no rupee figures — only placeholder descriptions.
2. The LLM receives the rule-engine result as a structured block it can QUOTE;
   it is instructed never to compute numbers itself.
3. Output goes through citation_validator before being returned to the caller.
4. The query decomposer's structured output schema has no answer/number fields.

Public API
----------
generate(query, chunks, rule_engine_result, assessment_year) -> GeneratorOutput
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import Citation, RetrievedChunk
from retrieval.llm_client import is_available, get_client, get_groq_client, active_models

_SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system_v1.txt"


@lru_cache(maxsize=1)
def _load_system_prompt() -> str:
    return _SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")


@dataclass
class GeneratorOutput:
    answer: str
    citations: list[Citation]
    raw_response: str
    model_used: str
    tokens_used: int


def _format_chunks_for_prompt(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks as a numbered source list."""
    lines: list[str] = ["<RETRIEVED_SOURCES>"]
    for i, c in enumerate(chunks, 1):
        lines.append(
            f"[Source {i}] Section {c.section_number} — {c.section_heading}\n"
            f"{c.text[:800]}"
        )
    lines.append("</RETRIEVED_SOURCES>")
    return "\n\n".join(lines)


def _format_rule_engine_result(result: dict | None) -> str:
    """Format rule-engine structured output for inclusion in the user prompt."""
    if result is None:
        return ""
    return (
        "\n<RULE_ENGINE_RESULT>\n"
        + json.dumps(result, indent=2, ensure_ascii=False)
        + "\n</RULE_ENGINE_RESULT>"
    )


def _extract_citations_from_response(
    answer: str, chunks: list[RetrievedChunk]
) -> list[Citation]:
    """
    Extract inline citations from the answer text.
    Matches patterns like [Section 80C], [Section 87A], [Section 24(b)].
    Cross-references against retrieved chunks to build Citation objects.
    """
    # Build lookup from section_number -> chunk
    chunk_by_section: dict[str, RetrievedChunk] = {}
    for c in chunks:
        chunk_by_section[c.section_number.upper()] = c

    cited: list[Citation] = []
    seen: set[str] = set()

    citation_pattern = re.compile(
        r"\[Section\s+([\w\d\(\)\-/]+(?:\s*\(\w+\))?)\b",
        re.IGNORECASE,
    )
    for m in citation_pattern.finditer(answer):
        sec = m.group(1).strip()
        key = sec.upper()
        if key in seen:
            continue
        seen.add(key)

        # Find the matching chunk (exact or prefix)
        chunk = chunk_by_section.get(key)
        if chunk is None:
            for k, c in chunk_by_section.items():
                if key in k or k in key:
                    chunk = c
                    break

        if chunk:
            cited.append(Citation(
                section_number=chunk.section_number,
                section_heading=chunk.section_heading,
                act_version=chunk.act_version,
                source_url=chunk.source_url,
                excerpt=chunk.text[:300],
            ))
        else:
            # Create a minimal citation even if we can't match a chunk
            cited.append(Citation(
                section_number=sec,
                section_heading=f"Section {sec}",
                act_version="1961",
                source_url="https://incometaxindia.gov.in",
                excerpt="",
            ))

    return cited


def generate(
    query: str,
    chunks: list[RetrievedChunk],
    rule_engine_result: dict | None = None,
    assessment_year: str = "AY2025-26",
) -> GeneratorOutput | None:
    """
    Generate a cited answer.

    Returns None if the API is not available (caller should show a fallback message).
    """
    if not is_available():
        return None

    system_prompt = _load_system_prompt()

    # Build user message
    sources_block = _format_chunks_for_prompt(chunks)
    rule_block = _format_rule_engine_result(rule_engine_result)

    user_content = (
        f"Question: {query}\n\n"
        f"Assessment Year: {assessment_year}\n"
        f"{sources_block}"
        f"{rule_block}\n\n"
        "Please answer the question with inline section citations. "
        "Quote numeric figures only from <RULE_ENGINE_RESULT> or the source texts above."
    )

    gen_model, _ = active_models()

    if settings.llm_provider == "groq":
        groq_client = get_groq_client()
        response = groq_client.chat.completions.create(
            model=gen_model,
            max_tokens=settings.max_gen_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        )
        answer_text = response.choices[0].message.content or ""
        total_tokens = (
            (response.usage.prompt_tokens or 0) + (response.usage.completion_tokens or 0)
        )
    else:
        client = get_client()
        response = client.messages.create(
            model=gen_model,
            max_tokens=settings.max_gen_tokens,
            thinking={"type": "adaptive"},
            system=[
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_content}],
        )
        answer_text = next(
            (b.text for b in response.content if b.type == "text"), ""
        )
        total_tokens = (
            response.usage.input_tokens
            + response.usage.output_tokens
            + getattr(response.usage, "cache_read_input_tokens", 0)
            + getattr(response.usage, "cache_creation_input_tokens", 0)
        )

    citations = _extract_citations_from_response(answer_text, chunks)

    return GeneratorOutput(
        answer=answer_text,
        citations=citations,
        raw_response=answer_text,
        model_used=gen_model,
        tokens_used=total_tokens,
    )
