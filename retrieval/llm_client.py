"""
LLM client abstraction — supports Anthropic and Groq providers.

Set LLM_PROVIDER=groq  + GROQ_API_KEY  in .env for free-tier Groq (Llama 3.3 70B).
Set LLM_PROVIDER=anthropic + ANTHROPIC_API_KEY for Claude.

If neither key is set, is_available() returns False and all callers degrade gracefully.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


@lru_cache(maxsize=1)
def is_available() -> bool:
    if settings.llm_provider == "groq":
        return bool(settings.groq_api_key)
    return bool(settings.anthropic_api_key)


@lru_cache(maxsize=1)
def get_client():
    """Return a cached Anthropic client (used only when provider=anthropic)."""
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set.")
    import anthropic
    return anthropic.Anthropic(api_key=settings.anthropic_api_key)


@lru_cache(maxsize=1)
def get_groq_client():
    """Return a cached Groq client (used only when provider=groq)."""
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY not set.")
    from groq import Groq
    return Groq(api_key=settings.groq_api_key)


def active_models() -> tuple[str, str]:
    """Return (generator_model, cheap_model) for the active provider."""
    if settings.llm_provider == "groq":
        return settings.groq_generator_model, settings.groq_cheap_model
    return settings.generator_model, settings.cheap_model
