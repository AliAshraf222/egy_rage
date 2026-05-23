"""
config.py — Centralized settings loaded from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── LLM Providers ────────────────────────────────────────────────────────
    GROQ_API_KEY: str = ""

    # ── Pinecone (cloud vector DB) ────────────────────────────────────────────
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "egy-rag"
    PINECONE_CLOUD: str = "aws"
    PINECONE_REGION: str = "us-east-1"

    # ── Embedding model ───────────────────────────────────────────────────────
    # HuggingFace BGE-base (768-dim, runs locally via sentence-transformers)
    EMBEDDING_MODEL: str = "BAAI/bge-base-en-v1.5"
    EMBEDDING_DIM: int = 768

    # ── Chunking ──────────────────────────────────────────────────────────────
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 100

    # ── Retrieval ─────────────────────────────────────────────────────────────
    TOP_K: int = 5

    # ── Agent LLM ─────────────────────────────────────────────────────────────
    # groq model to use for the agent
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # ── PDF path ──────────────────────────────────────────────────────────────
    PDF_PATH: str = "pdf/encyclopedia_of_ancient_egypt.pdf"


settings = Settings()
