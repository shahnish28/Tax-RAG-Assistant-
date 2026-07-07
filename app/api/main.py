"""
FastAPI application entry point.

Run:
    uvicorn app.api.main:app --reload --port 8000

OpenAPI docs:
    http://localhost:8000/docs
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="India Income-Tax RAG Assistant",
    description=(
        "RAG-powered assistant for individual income tax under the Income-tax Act 1961. "
        "All numeric computation is performed by a deterministic rule engine — the LLM "
        "only retrieves and narrates. Every answer is section-cited."
    ),
    version="1.0.0",
)

# Allow the Angular dev server (localhost:4200) and any local origin during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost:4201"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
