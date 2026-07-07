# India Income-Tax RAG Assistant

A portfolio-quality RAG assistant for **individual income tax** under the Income-tax Act 1961. Every factual claim is section-cited. All numeric tax math is done by a deterministic pure-Python rule engine — the LLM only retrieves and narrates, never computes.

---

## Key design invariants

| Invariant | How it's enforced |
|---|---|
| Every number traceable to a source | `generation/citation_validator.py` rejects ungrounded figures |
| LLM never computes tax | Rule engine called before LLM; LLM receives read-only result block |
| Leakage-proof prompt | `generation/prompts/system_v1.txt` contains no rupee figures |
| Always-present disclaimer | Hardcoded in `app/config.py`; attached to every response |
| Frontend renders, never computes | `/compare-regime` returns pre-computed `tax_saving`; Angular only displays it |

---

## Stack

| Layer | Technology |
|---|---|
| LLM | Claude API (`claude-opus-4-8` generation, `claude-haiku-4-5` reranking/decomposition) |
| Embeddings | `bge-small-en-v1.5` via sentence-transformers (local, free) |
| Vector store | ChromaDB (persistent local) |
| Keyword search | rank-bm25 (BM25Okapi) |
| Hybrid fusion | Reciprocal Rank Fusion (RRF, k=60) |
| Rule engine | Pure Python — slabs, deductions, 87A rebate, surcharge, cess |
| API | FastAPI + uvicorn |
| Frontend | Angular 18 SPA |

---

## Setup

### Prerequisites

```bash
python 3.11+
node 18+, npm 9+
```

### Backend

```bash
cd "d:\Tax Rag\Tax-RAG-Assistant-"

# Install Python dependencies
pip install -r requirements.txt

# Build the vector index (downloads BGE model once, ~25 MB)
python -m ingestion.build_index

# (Optional) set your Anthropic API key for full LLM responses
set ANTHROPIC_API_KEY=sk-ant-...

# Start the API server
uvicorn app.api.main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`. OpenAPI docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd "d:\Tax Rag\Tax-RAG-Assistant-\frontend"
npm install
npx ng serve          # dev server at http://localhost:4200
```

---

## CLI usage (no frontend needed)

```bash
# Ask a question (offline fallback if no API key)
python -m app.ask "What is the extra NPS deduction under 80CCD(1B)?"

# Force regime context
python -m app.ask "How much tax will I pay on 12 lakh income?" --regime new

# Interactive session
python -m app.ask --interactive

# Full JSON output
python -m app.ask "80C limit" --json
```

---

## Evaluation

```bash
# Run full pipeline eval (citation accuracy, numeric correctness, refusals)
python -m evals.run_eval --skip-generation   # skip LLM, retrieval eval only

# Run rule-engine unit tests (102 tests, 99%+ coverage)
pytest rule_engine/tests -q --cov=rule_engine

# Run API contract tests
pytest tests/test_api_contract.py -v
```

### Eval thresholds (Phase 4 results)

| Metric | Threshold | Result |
|---|---|---|
| Citation accuracy (Recall@5) | ≥ 0.85 | **0.907** ✓ |
| Numeric correctness | 1.00 | **1.00** ✓ |
| Refusal correctness | 1.00 | **1.00** ✓ |

---

## Project structure

```
Tax-RAG-Assistant-/
├── app/              config, orchestrator, FastAPI endpoints, CLI
├── data/             slab configs, section map, raw sources, ChromaDB
├── ingestion/        parse → chunk → embed → index pipeline
├── retrieval/        hybrid search, metadata filter, reranker, decomposer
├── rule_engine/      pure-Python tax calculator + 102 unit tests
├── generation/       LLM generator, citation validator, versioned prompts
├── evals/            golden eval set (51 pairs), eval runner, results
├── tests/            API contract tests
├── frontend/         Angular 18 SPA (chat + regime comparator)
└── docs/             architecture.md, lessons-and-skills.md
```

---

## Supported scope

- Individual income tax (salaried + self-employed)
- Assessment years: **AY2024-25** and **AY2025-26**
- Deductions: 80C, 80CCC, 80CCD(1B), 80CCE, 80D, 80E, 80EE, 80EEA, 80G, 80GG, 80TTA, 80TTB, 24(b), 10(13A)
- Regime comparison: old vs new (Section 115BAC)
- Rebate u/s 87A, surcharge (with marginal relief), 4% cess
- Standard deduction: ₹50,000 (old) / ₹75,000 (new, AY2025-26)

**Out of scope:** GST, corporate tax, customs duty, capital gains on property, gift tax, legal proceedings.

---

> **Disclaimer:** This tool provides general information only. It does not constitute professional tax or legal advice. Always consult a qualified Chartered Accountant for your specific situation.
