/**
 * app.js — Frontend logic for the Ancient Egypt RAG Agent UI.
 * Sessions are managed via HTTP cookies (set by the server automatically).
 */

const API_BASE = ""; // same origin as the FastAPI server

// ── Elements ──────────────────────────────────────────────────────────────────
const questionInput = document.getElementById("question-input");
const askBtn        = document.getElementById("ask-btn");
const clearBtn      = document.getElementById("clear-btn");
const newChatBtn    = document.getElementById("new-chat-btn");
const charCount     = document.getElementById("char-count");
const loading       = document.getElementById("loading");
const answerCard    = document.getElementById("answer-card");
const answerText    = document.getElementById("answer-text");
const copyBtn       = document.getElementById("copy-btn");
const chunksList    = document.getElementById("chunks-list");
const chunksCount   = document.getElementById("chunks-count");
const errorCard     = document.getElementById("error-card");
const errorText     = document.getElementById("error-text");
const statusBadge   = document.getElementById("status-badge");
const chips         = document.querySelectorAll(".suggestion-chip");

// ── Health check ──────────────────────────────────────────────────────────────
async function checkHealth() {
  statusBadge.textContent = "Checking…";
  statusBadge.className = "badge checking";
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      statusBadge.textContent = "● Online";
      statusBadge.className = "badge";
    } else {
      throw new Error("not ok");
    }
  } catch {
    statusBadge.textContent = "● Offline";
    statusBadge.className = "badge offline";
  }
}
checkHealth();

// ── Character counter ─────────────────────────────────────────────────────────
questionInput.addEventListener("input", () => {
  const len = questionInput.value.length;
  charCount.textContent = `${len} / 600`;
});

// ── Clear button (clears input only, keeps session) ───────────────────────────
clearBtn.addEventListener("click", () => {
  questionInput.value = "";
  charCount.textContent = "0 / 600";
  questionInput.focus();
});

// ── New Chat button (resets session + clears everything) ──────────────────────
newChatBtn.addEventListener("click", async () => {
  // Clear server-side memory + delete cookie
  try {
    await fetch(`${API_BASE}/clear`, { method: "POST" });
  } catch { /* ignore errors on clear */ }

  // Reset UI
  questionInput.value = "";
  charCount.textContent = "0 / 600";
  hide(answerCard);
  hide(errorCard);
  questionInput.focus();

  // Brief visual feedback
  newChatBtn.textContent = "✓ New Chat";
  setTimeout(() => { newChatBtn.textContent = "𓃀 New Chat"; }, 1200);
});

// ── Suggestion chips ──────────────────────────────────────────────────────────
chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    questionInput.value = chip.dataset.q;
    charCount.textContent = `${chip.dataset.q.length} / 600`;
    questionInput.focus();
  });
});

// ── Ask ───────────────────────────────────────────────────────────────────────
askBtn.addEventListener("click", submitQuestion);
questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) submitQuestion();
});

async function submitQuestion() {
  const question = questionInput.value.trim();
  if (!question) {
    questionInput.focus();
    return;
  }

  // UI reset
  hide(errorCard);
  show(loading);
  askBtn.disabled = true;

  try {
    // Session cookie is sent automatically by the browser
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || `Server error ${res.status}`);
    }

    renderAnswer(data);
  } catch (err) {
    showError(err.message || "An unexpected error occurred.");
  } finally {
    hide(loading);
    askBtn.disabled = false;
  }
}

// ── Render answer ─────────────────────────────────────────────────────────────
function renderAnswer({ answer, chunks_used }) {
  answerText.textContent = answer;

  // Chunks
  chunksList.innerHTML = "";
  chunksCount.textContent = chunks_used.length;

  chunks_used.forEach((chunk, i) => {
    const li = document.createElement("li");
    li.innerHTML = `<span class="chunk-num">Chunk ${i + 1}</span>${escapeHtml(chunk)}`;
    chunksList.appendChild(li);
  });

  show(answerCard);
  answerCard.scrollIntoView({ behavior: "smooth", block: "start" });

  // Reset copy button
  copyBtn.textContent = "Copy";
  copyBtn.className = "copy-btn";

  // Clear input for follow-up
  questionInput.value = "";
  charCount.textContent = "0 / 600";
  questionInput.focus();
}

// ── Copy answer ───────────────────────────────────────────────────────────────
copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(answerText.textContent);
    copyBtn.textContent = "Copied!";
    copyBtn.className = "copy-btn copied";
    setTimeout(() => {
      copyBtn.textContent = "Copy";
      copyBtn.className = "copy-btn";
    }, 2000);
  } catch {
    copyBtn.textContent = "Failed";
  }
});

// ── Error ─────────────────────────────────────────────────────────────────────
function showError(message) {
  errorText.textContent = message;
  show(errorCard);
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function show(el) { el.hidden = false; }
function hide(el) { el.hidden = true; }
function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
