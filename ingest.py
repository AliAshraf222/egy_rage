"""
ingest.py — One-time script: chunk the PDF, embed chunks, upload to Pinecone.

Run once before starting the API:
    python ingest.py
"""

import time
from pathlib import Path

import fitz  # pymupdf
from pinecone import Pinecone, ServerlessSpec

from config import settings
from embeddings import embed_batch


# ── Helpers ───────────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract all text from the PDF using pymupdf (fitz).
    pymupdf is far more robust than pypdf — it can handle broken xref tables,
    scanned PDFs with embedded text, and non-standard PDF structures.
    """
    doc = fitz.open(pdf_path)
    pages = []
    for page in doc:
        text = page.get_text("text")  # extract plain text
        if text.strip():
            pages.append(text)
    doc.close()
    return "\n".join(pages)


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text into overlapping fixed-size character chunks."""
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def get_or_create_index(pc: Pinecone) -> None:
    """Create Pinecone index if it does not exist yet."""
    existing = [idx.name for idx in pc.list_indexes()]
    if settings.PINECONE_INDEX_NAME not in existing:
        print(f"Creating index '{settings.PINECONE_INDEX_NAME}' …")
        pc.create_index(
            name=settings.PINECONE_INDEX_NAME,
            dimension=settings.EMBEDDING_DIM,
            metric="cosine",
            spec=ServerlessSpec(
                cloud=settings.PINECONE_CLOUD,
                region=settings.PINECONE_REGION,
            ),
        )
        # Wait until ready
        while not pc.describe_index(settings.PINECONE_INDEX_NAME).status["ready"]:
            time.sleep(1)
    else:
        print(f"Index '{settings.PINECONE_INDEX_NAME}' already exists.")


def upsert_vectors(index, chunks: list[str], embeddings: list[list[float]]) -> None:
    """Upsert chunk vectors into Pinecone in batches."""
    batch_size = 100
    vectors = [
        {"id": f"chunk-{i}", "values": embeddings[i], "metadata": {"text": chunks[i]}}
        for i in range(len(chunks))
    ]
    for i in range(0, len(vectors), batch_size):
        index.upsert(vectors=vectors[i : i + batch_size])
    print(f"Upserted {len(vectors)} vectors.")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    pdf_path = Path(settings.PDF_PATH)
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF not found at '{pdf_path}'. "
            "Place the file in the /pdf directory."
        )

    print("Step 1/4 — Extracting text from PDF …")
    text = extract_text_from_pdf(str(pdf_path))
    print(f"  Extracted {len(text):,} characters.")

    print("Step 2/4 — Chunking text …")
    chunks = chunk_text(text, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    print(f"  Created {len(chunks)} chunks.")

    print("Step 3/4 — Embedding chunks with Gemini (REST API) …")
    embeddings = embed_batch(chunks)
    print(f"  Generated {len(embeddings)} embeddings.")

    print("Step 4/4 — Uploading to Pinecone …")
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    get_or_create_index(pc)
    index = pc.Index(settings.PINECONE_INDEX_NAME)
    upsert_vectors(index, chunks, embeddings)

    print("\n✅ Ingestion complete! You can now start the API.")


if __name__ == "__main__":
    main()
