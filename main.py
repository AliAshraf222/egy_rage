"""
main.py — FastAPI application entry point.

Run with:
    uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routers import ask, health

app = FastAPI(
    title="Ancient Egypt RAG Agent",
    description=(
        "Production-ready AI agent that answers questions about Ancient Egypt "
        "using Retrieval-Augmented Generation (RAG) over the Encyclopedia of Ancient Egypt."
    ),
    version="1.0.0",
)

# ── CORS (allow the bundled frontend to call the API) ─────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(health.router, tags=["System"])
app.include_router(ask.router, tags=["Agent"])

# ── Static frontend (bonus UI) ────────────────────────────────────────────────
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
