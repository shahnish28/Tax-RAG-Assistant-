"""
CLI entry point for the India Income-Tax RAG Assistant.

Usage:
    python -m app.ask "What is the 87A rebate limit under the new regime?"
    python -m app.ask "I earn 15 lakh. Old or new regime?" --regime old
    python -m app.ask "What is the 80C limit?" --ay AY2025-26
    python -m app.ask --interactive
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.orchestrator import ask
from retrieval.llm_client import is_available


def _print_response(resp, show_json: bool = False) -> None:
    import os
    use_unicode = sys.platform != "win32" or os.environ.get("PYTHONIOENCODING", "").lower() == "utf-8"

    warn_char = "!" if not use_unicode else "⚠️"
    tick_char = "+" if not use_unicode else "✓"

    print()
    if resp.refused:
        print(f"[REFUSED: {resp.refusal_reason}]")
        print(resp.answer)
    else:
        print(resp.answer)

    if resp.rule_engine_used and resp.rule_engine_result:
        print("\n--- Rule Engine Result (authoritative numbers) ---")
        print(json.dumps(resp.rule_engine_result, indent=2))

    if resp.citations:
        print(f"\n--- Citations ({len(resp.citations)}) ---")
        for c in resp.citations:
            print(f"  [Section {c.section_number}] {c.section_heading}")
            print(f"    {c.source_url}")

    if resp.sub_queries and len(resp.sub_queries) > 1:
        print(f"\n--- Sub-queries used: {resp.sub_queries} ---")

    val_status = f"{tick_char} grounded" if resp.validation_passed else f"{warn_char} UNGROUNDED (answer replaced)"
    print(f"\n[validation: {val_status}]")
    print(f"\n{warn_char} {resp.disclaimer}")

    if show_json:
        print("\n--- Full JSON ---")
        print(json.dumps(resp.to_ask_response().model_dump(), indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="India Income-Tax RAG Assistant")
    parser.add_argument("question", nargs="?", help="Your tax question")
    parser.add_argument("--regime", choices=["old", "new"], default=None)
    parser.add_argument("--ay", default="AY2025-26", help="Assessment year (e.g. AY2025-26)")
    parser.add_argument("--no-rerank", action="store_true", help="Skip LLM reranker")
    parser.add_argument("--json", action="store_true", help="Print full JSON response")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    args = parser.parse_args()

    if not is_available():
        print("[INFO] ANTHROPIC_API_KEY not set. Answers will be in offline fallback mode.")
        print("       Set ANTHROPIC_API_KEY in your environment or a .env file for full responses.\n")

    if args.interactive:
        print("India Income-Tax RAG Assistant (type 'quit' to exit)")
        print("=" * 60)
        while True:
            try:
                q = input("\nYour question: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if q.lower() in ("quit", "exit", "q"):
                break
            if not q:
                continue
            resp = ask(q, regime_hint=args.regime, assessment_year=args.ay,
                       use_rerank=not args.no_rerank)
            _print_response(resp, show_json=args.json)
        return

    if not args.question:
        parser.print_help()
        sys.exit(1)

    resp = ask(
        args.question,
        regime_hint=args.regime,
        assessment_year=args.ay,
        use_rerank=not args.no_rerank,
    )
    _print_response(resp, show_json=args.json)


if __name__ == "__main__":
    main()
