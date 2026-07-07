# India Tax RAG Assistant — Architecture

## Overview

An India income-tax RAG assistant for individuals. Every factual claim is cited to an
exact section number and source document. All numeric tax calculations are performed by a
deterministic, fully unit-tested pure-Python rule engine — the LLM never computes tax
amounts, deduction caps, or slab rates.

## Stack

| Layer | Choice |
|---|---|
| Generator / grader / decomposer | Claude API (`claude-opus-4-8` / `claude-haiku-4-5`) |
| Embeddings | Local BGE (`bge-small-en-v1.5`) via sentence-transformers |
| Vector store | ChromaDB (persistent, local) |
| Keyword search | rank-bm25 (BM25Okapi) |
| API | FastAPI + uvicorn |
| Frontend | Angular |

## Request flow

```
User question
    │
    ▼
Scope classifier (haiku) ── out-of-scope ──► refusal + disclaimer
    │ in-scope
    ▼
Numeric intent check ─── yes ──► Rule Engine (pure Python) ──► structured result
    │ no                                                              │
    ▼                                                                 │
Query decomposer (haiku, structured output)                           │
    │                                                                 │
    ▼                                                                 │
Metadata filter (regime / AY from query)                              │
    │                                                                 │
    ▼                                                                 │
Hybrid retrieval: BGE dense + BM25 ──► RRF merge ──► LLM reranker    │
    │                                                                 │
    ▼                                                                 │
[Optional] Corrective grader: score chunks, re-query if score < 0.5  │
    │                                                                 │
    ▼                                                                 │
Generator (opus-4-8): retrieved chunks + rule-engine result ──────────┘
    │     → inline citations, placeholders only for numbers
    ▼
Citation validator: every number in answer traced to a source
    │
    ▼
Response: cited answer + disclaimer
```

## Rule Engine / LLM separation invariant

- The rule engine is the **only** source of tax numbers. It is pure Python, no LLM,
  no network, fully deterministic.
- The generator prompt contains **placeholder tokens** (`<RULE_ENGINE_TOTAL>` etc.) not
  live rupee figures. A prompt-grep unit test fails if any rupee pattern appears in prompt
  files.
- `generation/citation_validator.py` extracts every number from the generated answer and
  asserts each traces to a retrieved chunk or a rule-engine result field. Any unmatched
  number triggers a regeneration, then an error.

## Data sources

| Source | Use |
|---|---|
| Income-tax Act 1961 (indiacode.nic.in) | Primary deduction/exemption/slab text |
| Income Tax Act 2025 (section mapping only in v1) | Old↔new section number mapping |
| incometax.gov.in FAQs | Plain-language grounding |
| `data/slab_config/*.json` | Versioned slab / rebate / surcharge / cess configs |
| `data/raw/section_map.json` | Hand-curated old↔new section mapping |

## API endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Liveness probe; reports LLM availability |
| `POST` | `/ask` | Full RAG pipeline → cited answer + disclaimer |
| `POST` | `/compare-regime` | Rule-engine-only regime comparison (no LLM) |

`/compare-regime` returns a pre-computed `tax_saving` and `lower_regime` field.
The Angular frontend renders these directly — it **never** derives or recomputes a tax figure.

## Frontend

Angular 18 SPA (`frontend/`). Two tabs:

1. **Ask a Question** — chat UI with typing indicator, inline citation chips (click to expand
   excerpt + source URL), regime/AY selectors, rule-engine badge, sub-query disclosure.
2. **Compare Regimes** — form for income + deductions → table of old/new tax breakdown +
   "better regime" winner badge. All figures come from `/compare-regime` API.

Persistent disclaimer banner across both tabs.

## Eval thresholds (Phase 4 gate)

| Metric | Threshold | Achieved |
|---|---|---|
| Citation accuracy (Recall@5) | ≥ 0.85 | 0.907 |
| Numeric correctness (rule engine) | 1.00 | 1.00 |
| Groundedness (citation validator) | ≥ 0.90 | SKIP (no API key) |
| Refusal correctness | 1.00 | 1.00 |

## Leakage guards (LLM cannot output tax numbers it invented)

1. `citation_validator.py` — every number in the answer traced to chunk text or rule-engine JSON
2. `query_rewriter.py` — structured output schema has no answer/number fields (Haiku)
3. `reranker.py` — structured scores only; text discarded (Haiku)
4. `generation/prompts/system_v1.txt` — no rupee figures; placeholders only
5. Orchestrator calls rule engine **before** the LLM; LLM receives a read-only result block
6. `/compare-regime` returns `tax_saving` pre-computed; frontend cannot derive it

## Folder structure

```
Tax-RAG-Assistant-/
├── app/                    # config + orchestrator + FastAPI
│   ├── config.py
│   ├── schemas.py
│   ├── orchestrator.py
│   ├── ask.py              # CLI entry point
│   └── api/
│       ├── main.py         # FastAPI app + CORS
│       └── routes.py       # /ask, /compare-regime, /health
├── data/
│   ├── raw/                # source PDFs/HTML + section_map.json
│   ├── processed/          # section-chunked JSON
│   ├── slab_config/        # versioned AY JSON configs
│   ├── corrections/        # manual parse-fix JSONs
│   └── chroma/             # ChromaDB persistence
├── ingestion/              # parse → chunk → embed → index
├── retrieval/              # hybrid search + reranker + corrective grader
├── rule_engine/            # pure-Python tax calculator (no LLM)
│   └── tests/
├── generation/             # generator + citation validator
│   └── prompts/
├── evals/                  # golden eval set + scoring
│   └── results/
├── tests/                  # API contract + integration tests
├── frontend/               # Angular 18 SPA
│   └── src/app/
│       ├── chat/           # chat component
│       ├── regime-compare/ # regime comparator form
│       └── tax-api.service.ts
└── docs/
```
