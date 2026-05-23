"""
retriever.py — Vector-search tool used by the agent.
"""

from pinecone import Pinecone

from config import settings
from embeddings import embed_single

# Lazy-initialised so the module is importable without live credentials during tests
_pinecone_index = None


def _get_index():
    global _pinecone_index
    if _pinecone_index is None:
        pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        _pinecone_index = pc.Index(settings.PINECONE_INDEX_NAME)
    return _pinecone_index


def retrieve(query: str, top_k: int | None = None) -> list[str]:
    """
    Embed *query* and return the top-k most relevant text chunks from Pinecone.

    Args:
        query:  The user's question or search string.
        top_k:  Number of chunks to return (defaults to settings.TOP_K).

    Returns:
        List of raw text strings, most relevant first.
    """
    k = top_k or settings.TOP_K

    # Embed the query via REST API
    query_vector = embed_single(query)

    # Search Pinecone
    index = _get_index()
    response = index.query(
        vector=query_vector,
        top_k=k,
        include_metadata=True,
    )

    chunks = [match["metadata"]["text"] for match in response["matches"]]
    return chunks
