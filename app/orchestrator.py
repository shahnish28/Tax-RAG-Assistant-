"""
Orchestrator — the main pipeline that ties every component together.

Flow:
  1. Scope classifier: refuse out-of-scope questions (GST, corporate, legal)
  2. Numeric-intent check: does this question require a tax calculation?
  3. [If numeric] Extract income params, call rule engine (pure Python, no LLM)
  4. Query decompose → retrieve (hybrid RRF) → rerank
  5. [Optional corrective grader] Re-query if retrieval confidence is low
  6. Generate: LLM receives retrieved chunks + rule-engine result (if any)
  7. Citation validate: reject answer if any number is ungrounded
  8. Assemble final response with disclaimer

LEAKAGE GUARD reminder:
All numeric computation (step 3) happens BEFORE the LLM ever sees the query.
The LLM (step 6) receives the RESULT of that computation as a structured block
it can only QUOTE — never extend or recompute.

Public API
----------
ask(query, regime_hint, assessment_year, *, use_rerank, use_corrective)
    -> OrchestratorResponse
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.schemas import AskRequest, AskResponse, Citation, RetrievedChunk
from generation.citation_validator import validate as validate_citations
from generation.generator import GeneratorOutput, generate
from retrieval.retrieve import RetrievalResult, retrieve


# ─── Scope classifier ────────────────────────────────────────────────────────

_OUT_OF_SCOPE_PATTERNS = [
    re.compile(pat, re.IGNORECASE)
    for pat in [
        r"\bgst\b|\bgoods\s+and\s+services\s+tax\b",
        r"\bcorporate\s+(?:tax|income)\b|\bpvt\s+ltd\b|\bcompany\s+tax\b",
        r"\bcustoms\s+duty\b|\bexcise\s+duty\b|\bvat\b|\bservice\s+tax\b",
        r"\blegal\s+action\b|\bcourt\b|\btribunal\b|\b(?:file|take)\s+(?:a\s+)?(?:case|suit)\b",
        r"\bcapital\s+gains\s+on\s+(?:property|real\s+estate|land)\b",
        r"\bgift\s+tax\b|\bestate\s+duty\b",
    ]
]

# AYs for which we have slab config and indexed data
_SUPPORTED_AYS = frozenset({"AY2024-25", "AY2025-26"})
_AY_IN_QUERY = re.compile(r"\bAY\s*(\d{4}-\d{2,4})\b", re.IGNORECASE)

# Sections that exist in our index (normalized: uppercase, no parens/hyphens)
_KNOWN_SECTIONS_NORM = frozenset({
    "16", "16IA", "1013A", "24B",
    "80C", "80CC", "80CCC", "80CCD", "80CCD1", "80CCD1B", "80CCD2", "80CCE",
    "80D", "80DD", "80DDB", "80E", "80EE", "80EEA",
    "80G", "80GGA", "80GG", "80GGC",
    "80TTA", "80TTB", "80U",
    "87A", "115BAC",
    "SLABRATESAY202526",
})
_EXPLICIT_SECTION_PAT = re.compile(r"\bsection\s+([\w()]+)\b", re.IGNORECASE)


def _normalise_sec(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def _is_out_of_scope(query: str) -> str | None:
    """Return a short explanation if the query is out of scope, else None."""
    for pat in _OUT_OF_SCOPE_PATTERNS:
        if pat.search(query):
            return (
                "This question appears to be about a topic outside my scope "
                "(I cover individual income tax under the Income-tax Act 1961). "
                "I cannot help with GST, corporate tax, customs duty, legal proceedings, "
                "or other non-individual-income-tax matters."
            )
    return None


def _no_data_refusal(query: str) -> str | None:
    """
    Refuse queries that reference an unsupported assessment year or a section
    not present in our indexed corpus. Returns a refusal message or None.
    """
    # Check for explicit AY references beyond our supported set
    for m in _AY_IN_QUERY.finditer(query):
        ay = "AY" + m.group(1).replace(" ", "")
        if ay not in _SUPPORTED_AYS:
            return (
                f"I don't have grounded tax data for {ay}. "
                "My knowledge covers AY2024-25 and AY2025-26 only. "
                "Please consult the official incometax.gov.in website for other assessment years."
            )

    # Check for explicit "Section X" references that aren't in our corpus
    for m in _EXPLICIT_SECTION_PAT.finditer(query):
        raw = m.group(1)
        norm = _normalise_sec(raw)
        if not any(norm in k or k in norm for k in _KNOWN_SECTIONS_NORM):
            return (
                f"Section {raw} is not within my knowledge base. "
                "I cover individual income tax deductions (80C–80U), exemptions, "
                "slabs, and rebates under the Income-tax Act 1961."
            )

    return None


# ─── Numeric intent + parameter extraction ───────────────────────────────────

_NUMERIC_PATTERNS = re.compile(
    r"""
    \b(?:
        (?:what|how\s+much|calculate|compute|tell\s+me)\s+
        (?:is|will|would|should)?\s*
        (?:my|the|total|net)?\s*
        (?:tax|tax\s+liability|income\s+tax|taxable|deduction|saving|difference)
    |
        (?:tax|liability|saving)\s+(?:on|for|of)\s+
        (?:income|salary|Rs|₹|a)
    |
        how\s+much\s+(?:tax|deduction|can\s+I\s+(?:save|claim|deduct))
    |
        (?:compare|which\s+regime|old\s+vs\s+new|which\s+is\s+better)
    |
        (?:old|new)\s+regime\s+(?:tax|comparison|benefit|saving)
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

_INCOME_PATTERN = re.compile(
    r"""
    (?:
        (?:income|salary|earn(?:ing)?s?)\s+(?:is|of|=)?\s*
        |Rs\.?\s*|₹\s*
    )
    ([\d,]+(?:\.\d+)?)\s*
    (?:lakh|L|lacs?|crore|cr)?
    \b
    """,
    re.IGNORECASE | re.VERBOSE,
)

_80C_PATTERN = re.compile(
    r"""
    (?:invest|put|claim|contribute)\s+(?:Rs\.?\s*|₹\s*)?([\d,]+(?:\.\d+)?)\s*
    (?:lakh|L|lacs?)?\s*(?:in|to|under|for)?\s*(?:80C|PPF|ELSS|EPF|LIC)
    |
    (?:80C|PPF|ELSS)\s+(?:of|=|is)?\s*(?:Rs\.?\s*|₹\s*)?([\d,]+(?:\.\d+)?)\s*(?:lakh|L)?
    """,
    re.IGNORECASE | re.VERBOSE,
)


def _parse_amount(s: str) -> int | None:
    """Parse a string like '1.5', '150000', '1,50,000' into integer rupees."""
    s = s.replace(",", "")
    try:
        val = float(s)
        # Infer units: if the number looks like it's in "lakh" range
        if val < 1000:
            val *= 100_000
        return int(val)
    except ValueError:
        return None


def _extract_numeric_params(query: str) -> dict:
    """Try to extract income and deduction params from the query text."""
    params: dict = {}

    m = _INCOME_PATTERN.search(query)
    if m:
        amount_str = m.group(1)
        # Check if "lakh" nearby
        context = query[max(0, m.start() - 5):m.end() + 10].lower()
        val = _parse_amount(amount_str)
        if val and "lakh" in context and val < 1_000_000:
            val *= 100_000
        elif val and "crore" in context:
            val *= 10_000_000
        if val:
            params["gross_total_income"] = val

    # 80C
    m80c = _80C_PATTERN.search(query)
    if m80c:
        amt_str = m80c.group(1) or m80c.group(2)
        if amt_str:
            claimed = _parse_amount(amt_str)
            if claimed:
                params.setdefault("claimed_deductions", {})["80C"] = min(claimed, 150_000)

    return params


def _needs_rule_engine(query: str) -> bool:
    return bool(_NUMERIC_PATTERNS.search(query))


# ─── Rule engine dispatcher ───────────────────────────────────────────────────

def _call_rule_engine(
    query: str,
    params: dict,
    regime_hint: str | None,
    assessment_year: str,
) -> dict | None:
    """
    Call the rule engine with extracted params. Returns a structured result dict
    or None if not enough params were available.

    ALL arithmetic happens here — the LLM only narrates this output.
    """
    from rule_engine.models import AgeCategory, Regime
    from rule_engine.regime_comparator import compare_regimes

    income = params.get("gross_total_income")
    if not income:
        return None

    claimed = params.get("claimed_deductions", {})
    age_cat = AgeCategory.BELOW_60

    try:
        cmp = compare_regimes(
            income,
            claimed,
            assessment_year,
            age_category=age_cat,
            is_salaried=True,
        )

        result = {
            "gross_total_income": income,
            "claimed_deductions": claimed,
            "assessment_year": assessment_year,
            "old_regime": {
                "taxable_income": cmp.old.taxable_income,
                "tax_before_rebate": cmp.old.tax_before_rebate,
                "rebate_87a": cmp.old.rebate_87a,
                "surcharge": cmp.old.surcharge,
                "cess": cmp.old.cess,
                "total_tax": cmp.old.total_tax,
                "rules_applied": list(cmp.old.rules_applied),
            },
            "new_regime": {
                "taxable_income": cmp.new.taxable_income,
                "tax_before_rebate": cmp.new.tax_before_rebate,
                "rebate_87a": cmp.new.rebate_87a,
                "surcharge": cmp.new.surcharge,
                "cess": cmp.new.cess,
                "total_tax": cmp.new.total_tax,
                "rules_applied": list(cmp.new.rules_applied),
            },
            "lower_regime": cmp.lower_regime.value,
            "tax_saving": cmp.tax_saving,
        }

        # If the user asked specifically about one regime, also include single-regime
        if regime_hint:
            target = result["old_regime" if regime_hint == "old" else "new_regime"]
            result["requested_regime_total_tax"] = target["total_tax"]

        return result

    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc), "note": "Rule engine could not compute for these params"}


# ─── Main orchestrator ───────────────────────────────────────────────────────

@dataclass
class OrchestratorResponse:
    question: str
    answer: str
    citations: list[Citation]
    rule_engine_used: bool
    rule_engine_result: dict | None
    retrieval_result: RetrievalResult | None
    sub_queries: list[str]
    disclaimer: str
    refused: bool
    refusal_reason: str | None
    validation_passed: bool
    validation_warnings: list[str] = field(default_factory=list)

    def to_ask_response(self) -> AskResponse:
        return AskResponse(
            question=self.question,
            answer=self.answer,
            citations=self.citations,
            rule_engine_used=self.rule_engine_used,
            disclaimer=self.disclaimer,
            sub_queries=self.sub_queries,
        )


def ask(
    query: str,
    regime_hint: str | None = None,
    assessment_year: str = "AY2025-26",
    *,
    use_rerank: bool = True,
    use_corrective: bool = False,
    max_regen_attempts: int = 1,
) -> OrchestratorResponse:
    """
    Full pipeline: scope check → rule engine → retrieve → generate → validate.
    """
    # 1. Scope classifier
    out_of_scope = _is_out_of_scope(query)
    if out_of_scope:
        return OrchestratorResponse(
            question=query,
            answer=out_of_scope,
            citations=[],
            rule_engine_used=False,
            rule_engine_result=None,
            retrieval_result=None,
            sub_queries=[query],
            disclaimer=settings.disclaimer,
            refused=True,
            refusal_reason="out_of_scope",
            validation_passed=True,
        )

    # 1b. No-data guardrail (unsupported AY or unknown section)
    no_data = _no_data_refusal(query)
    if no_data:
        return OrchestratorResponse(
            question=query,
            answer=no_data,
            citations=[],
            rule_engine_used=False,
            rule_engine_result=None,
            retrieval_result=None,
            sub_queries=[query],
            disclaimer=settings.disclaimer,
            refused=True,
            refusal_reason="no_grounded_source",
            validation_passed=True,
        )

    # 2. Numeric intent + rule engine
    re_result: dict | None = None
    rule_engine_used = False

    if _needs_rule_engine(query):
        params = _extract_numeric_params(query)
        if params:
            re_result = _call_rule_engine(query, params, regime_hint, assessment_year)
            if re_result and "error" not in re_result:
                rule_engine_used = True

    # 3. Retrieve
    retrieval = retrieve(
        query,
        regime_hint=regime_hint,
        assessment_year=assessment_year,
        top_k=settings.top_k_rerank,
        use_decomposition=True,
        use_rerank=use_rerank,
    )

    chunks = retrieval.chunks

    # 4. No-answer check: if no chunks retrieved, refuse
    if not chunks:
        return OrchestratorResponse(
            question=query,
            answer=(
                "I don't have a grounded source for this question in my knowledge base. "
                "Please consult the official incometax.gov.in website or a chartered accountant."
            ),
            citations=[],
            rule_engine_used=rule_engine_used,
            rule_engine_result=re_result,
            retrieval_result=retrieval,
            sub_queries=retrieval.sub_queries,
            disclaimer=settings.disclaimer,
            refused=True,
            refusal_reason="no_grounded_source",
            validation_passed=True,
        )

    # 5. Generate (with regeneration loop if citation validator fails)
    answer_text = ""
    citations: list[Citation] = []
    validation_passed = True
    warnings: list[str] = []

    for attempt in range(max_regen_attempts + 1):
        gen_out: GeneratorOutput | None = generate(
            query, chunks, re_result, assessment_year
        )

        if gen_out is None:
            # No API key — produce a structured fallback answer
            answer_text = _fallback_answer(query, chunks, re_result, assessment_year)
            citations = []
            validation_passed = True
            break

        answer_text = gen_out.answer
        citations = gen_out.citations

        # 6. Citation validate
        vresult = validate_citations(
            answer=answer_text,
            chunk_texts=[c.text for c in chunks],
            chunk_section_numbers=[c.section_number for c in chunks],
            rule_engine_result=re_result,
        )

        if vresult.valid:
            validation_passed = True
            if vresult.ungrounded_citations:
                warnings.append(
                    f"Ungrounded section citations (warning): {vresult.ungrounded_citations}"
                )
            break
        else:
            validation_passed = False
            warnings.append(f"Attempt {attempt + 1}: {vresult.rejection_reason}")
            if attempt == max_regen_attempts:
                # Replace ungrounded answer with a safe fallback
                answer_text = (
                    "I retrieved relevant information but could not produce a fully "
                    "grounded answer for this question. Please refer to the cited sources "
                    "below or consult a chartered accountant."
                )
                citations = []

    return OrchestratorResponse(
        question=query,
        answer=answer_text,
        citations=citations,
        rule_engine_used=rule_engine_used,
        rule_engine_result=re_result,
        retrieval_result=retrieval,
        sub_queries=retrieval.sub_queries,
        disclaimer=settings.disclaimer,
        refused=False,
        refusal_reason=None,
        validation_passed=validation_passed,
        validation_warnings=warnings,
    )


def _fallback_answer(
    query: str,
    chunks: list[RetrievedChunk],
    re_result: dict | None,
    assessment_year: str,
) -> str:
    """
    Produce a rule-based plain-text answer when no LLM is available.
    Used for offline operation / testing without an API key.
    """
    lines = [f"**Answer (offline mode — no LLM available)**\n"]
    lines.append(f"Query: {query}\n")

    if re_result and "error" not in re_result:
        lines.append("**Tax Calculation (Rule Engine):**")
        if "lower_regime" in re_result:
            lr = re_result["lower_regime"]
            saving = re_result.get("tax_saving", 0)
            old_tax = re_result.get("old_regime", {}).get("total_tax", "N/A")
            new_tax = re_result.get("new_regime", {}).get("total_tax", "N/A")
            lines.append(f"- Old regime tax: Rs {old_tax:,}" if isinstance(old_tax, int) else f"- Old regime tax: {old_tax}")
            lines.append(f"- New regime tax: Rs {new_tax:,}" if isinstance(new_tax, int) else f"- New regime tax: {new_tax}")
            lines.append(f"- Lower regime: {lr.upper()} (saves Rs {saving:,})" if isinstance(saving, int) else f"- Lower regime: {lr}")
        lines.append("")

    lines.append("**Retrieved Sources:**")
    for i, c in enumerate(chunks[:3], 1):
        lines.append(f"{i}. Section {c.section_number}: {c.section_heading}")
        lines.append(f"   {c.text[:200]}...")

    return "\n".join(lines)
