"""
agent.py — AI Agent that calls the retrieval tool and generates an answer.

Uses Groq (LLaMA 3.3 70B) as the reasoning LLM.
Supports conversation memory via session IDs for follow-up questions.
Rewrites follow-up queries using conversation context before retrieval.
"""

import uuid
from collections import defaultdict

from groq import Groq

from config import settings
from retriever import retrieve

_client = Groq(api_key=settings.GROQ_API_KEY)

# ── In-memory conversation store ─────────────────────────────────────────────
# Maps session_id → list of {"role": ..., "content": ...} messages
_sessions: dict[str, list[dict]] = defaultdict(list)

# Keep at most N past exchanges (user+assistant pairs) to avoid token overflow
MAX_HISTORY = 6  # 6 messages = 3 full Q&A turns

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """\
You are an expert AI assistant specialising in Ancient Egyptian history and culture.
You have access to a knowledge base from the book "Encyclopedia of Ancient Egypt" by Margaret Bunson.

Rules:
1. You MUST use the retrieved context to answer. Do NOT answer from memory alone.
2. If the context does not contain enough information, say so honestly: "I don't know, this is not in the knowledge base."
3. Be concise, factual, and cite specific details from the context.
4. Never fabricate names, dates, or events.
5. When the user asks a follow-up question, use conversation history AND the new context to give a coherent answer.
6. The user can ask you questions in Arabic; answer seamlessly in the language they used.
7. Anticipate and tolerate typos, phonetic spellings, or misspellings of Egyptian names/places (e.g., writing "abo simple" instead of "Abu Simbel"). Intelligently map the user's typo to the correct term found in the context and use the correct spelling in your answer.
"""
# the user can type misplles

# ── Query rewrite prompt ──────────────────────────────────────────────────────
REWRITE_PROMPT = """\
You are a query rewriter. Given the conversation history and a follow-up question,
rewrite the follow-up into a standalone search query that can be used to search a knowledge base.

Rules:
- Replace all pronouns (him, her, it, they, etc.) with the actual names/topics from the conversation.
- Make the query specific and self-contained.
- Output ONLY the rewritten query, nothing else. No explanations.
- If the question is already standalone, return it as-is.
- Correct any obvious typos, phonetic spellings, or misspellings, especially for Egyptian names and places (e.g., "abo simple" -> "Abu Simbel"), to ensure accurate search results.
"""


def _build_context_block(chunks: list[str]) -> str:
    lines = []
    for i, chunk in enumerate(chunks, 1):
        lines.append(f"[Chunk {i}]\n{chunk.strip()}")
    return "\n\n".join(lines)


def _trim_history(history: list[dict]) -> list[dict]:
    """Keep only the last MAX_HISTORY messages to stay within token limits."""
    if len(history) > MAX_HISTORY:
        return history[-MAX_HISTORY:]
    return history


def _rewrite_query(question: str, history: list[dict]) -> str:
    """
    Use conversation history to rewrite a follow-up question into a
    standalone search query. This ensures the retriever fetches the
    right chunks even for vague follow-ups like "tell me more about him".
    """
    if not history:
        return question  # first question — no rewriting needed

    # Build a compact history summary for the rewriter
    messages = [
        {"role": "system", "content": REWRITE_PROMPT},
        *history[-4:],  # last 2 Q&A turns for context
        {"role": "user", "content": f"Follow-up question: {question}\n\nRewritten standalone query:"},
    ]

    response = _client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=messages,
        temperature=0.0,
        max_tokens=150,
    )

    rewritten = response.choices[0].message.content.strip()
    print(f"  🔄 Query rewrite: \"{question}\" → \"{rewritten}\"")
    return rewritten


def ask(question: str, session_id: str | None = None) -> dict:
    """
    Run the RAG agent with conversation memory:
      1. Rewrite follow-up questions into standalone search queries.
      2. Retrieve relevant chunks from the vector store.
      3. Build messages with conversation history + new context.
      4. Generate answer and save to session memory.

    Args:
        question:   The user's question.
        session_id: Optional session ID for follow-up conversations.
                    If None, a new session is created.

    Returns:
        {"answer": str, "chunks_used": list[str], "session_id": str}
    """
    # Create or reuse session
    if not session_id:
        session_id = str(uuid.uuid4())

    history = _trim_history(_sessions[session_id])

    # Step 1 — Rewrite query for better retrieval
    search_query = _rewrite_query(question, history)

    # Step 2 — Retrieve using the rewritten query
    chunks = retrieve(search_query)

    # Step 3 — Build messages
    context_block = _build_context_block(chunks)
    user_message = (
        f"Context from the knowledge base:\n\n{context_block}\n\n"
        f"Question: {question}\n\n"
        "Answer (based only on the context above):"
    )

    # Build full message list: system + history + new question
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {"role": "user", "content": user_message},
    ]

    # Step 4 — Generate
    response = _client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=2048,
    )

    answer = response.choices[0].message.content.strip()

    # Step 5 — Save to memory (short version without chunks to save tokens)
    _sessions[session_id].append({"role": "user", "content": question})
    _sessions[session_id].append({"role": "assistant", "content": answer})

    return {"answer": answer, "chunks_used": chunks, "session_id": session_id}


def clear_session(session_id: str) -> None:
    """Clear conversation history for a session."""
    _sessions.pop(session_id, None)
