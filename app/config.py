"""Centralised settings — all tunable values live here, never hard-coded elsewhere."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM provider: "anthropic" | "groq" ───────────────────────────────────
    llm_provider: str = Field(default="groq", alias="LLM_PROVIDER")

    # Anthropic
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    generator_model: str = "claude-opus-4-8"
    cheap_model: str = "claude-haiku-4-5"

    # Groq (OpenAI-compatible, free tier)
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_generator_model: str = "llama-3.3-70b-versatile"
    groq_cheap_model: str = "llama-3.1-8b-instant"

    # ── Embeddings ────────────────────────────────────────────────────────────
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_device: str = "cpu"

    # ── ChromaDB ─────────────────────────────────────────────────────────────
    chroma_persist_dir: Path = ROOT / "data" / "chroma"
    chroma_collection_name: str = "tax_chunks"

    # ── BM25 ─────────────────────────────────────────────────────────────────
    bm25_index_path: Path = ROOT / "data" / "bm25_index.pkl"

    # ── Data paths ────────────────────────────────────────────────────────────
    slab_config_dir: Path = ROOT / "data" / "slab_config"
    section_map_path: Path = ROOT / "data" / "raw" / "section_map.json"
    processed_dir: Path = ROOT / "data" / "processed"
    golden_eval_path: Path = ROOT / "evals" / "golden_eval_set.json"

    # ── Retrieval ─────────────────────────────────────────────────────────────
    top_k_dense: int = 10
    top_k_bm25: int = 10
    top_k_rerank: int = 5
    rrf_k: int = 60                    # standard RRF constant
    corrective_confidence_threshold: float = 0.5
    max_requery_attempts: int = 1

    # ── Generation ────────────────────────────────────────────────────────────
    max_gen_tokens: int = 2048
    system_prompt_path: Path = ROOT / "generation" / "prompts" / "system_v1.txt"

    # ── API ───────────────────────────────────────────────────────────────────
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_cors_origins: list[str] = ["http://localhost:4200"]  # Angular dev server

    # ── Scope guardrail ───────────────────────────────────────────────────────
    disclaimer: str = (
        "⚠️ This is an AI assistant for general information only. "
        "It does not constitute professional tax or legal advice. "
        "Consult a qualified chartered accountant for your specific situation."
    )
    out_of_scope_topics: list[str] = [
        "gst", "goods and services tax", "corporate tax", "company tax",
        "customs duty", "excise duty", "vat", "service tax",
        "capital gains on property", "gift tax", "estate",
        "legal advice", "court", "tribunal", "appeal", "penalty procedure",
    ]


settings = Settings()
