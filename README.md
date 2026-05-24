# 𓂀 Ancient Egypt RAG AI Agent



https://github.com/user-attachments/assets/bd2299d0-d955-4927-96b8-7b6ecfb5c397








A highly focused, production-ready Retrieval-Augmented Generation (RAG) system built to answer questions about Ancient Egypt. This agent acts as a virtual historian, strictly grounding its answers in the provided knowledge base (*The Encyclopedia of Ancient Egypt*).

![Ancient Egypt Agent UI](project_documentation.txt) 

## ✨ Features

- **Context-Aware Memory:** Handles follow-up questions intelligently. (e.g., "Tell me about Ramses II", followed by "What were his main battles?").
- **Smart Query Rewriting:** Automatically corrects typos and expands pronouns in follow-up queries before retrieval (e.g., "abo simple" -> "Abu Simbel") to ensure accurate vector search.
- **Multilingual Support:** Seamlessly answers questions in English, Arabic, and other languages.
- **Fully Offline Embeddings:** Uses the HuggingFace `BAAI/bge-base-en-v1.5` model locally via `sentence-transformers` for embedding chunks—no external embedding APIs or rate limits.
- **Robust PDF Parsing:** Uses `pymupdf` (`fitz`) to safely and completely extract text, even from heavily formatted or corrupted PDF documents.
- **Fast Generation:** Powered by **Groq** (LLaMA 3.3 70B) for near-instantaneous reasoning and answer generation.
- **Cloud Vector DB:** Stores document embeddings in **Pinecone** for extremely fast similarity searches.
- **Beautiful UI:** A responsive, Ancient Egyptian-themed frontend built with vanilla HTML/CSS/JS, featuring glassmorphism, animated hieroglyphs, and session management.

## 🏗️ Architecture overview

1. **Ingestion Pipeline (`ingest.py`)**: 
   - Reads the PDF -> Chunks the text (800 chars, 100 overlap) -> Generates local BGE embeddings -> Upserts to Pinecone.
2. **API Backend (`main.py`)**:
   - Built with **FastAPI**. Exposes `/ask` (RAG endpoint), `/clear` (session clear), and `/health` endpoints.
3. **Agent Logic (`agent.py` & `retriever.py`)**:
   - Manages memory sessions.
   - Rewrites follow-up queries for accurate semantic search.
   - Retrieves the Top-K chunks from Pinecone.
   - Constructs a strict prompt for the Groq LLM to generate a grounded answer.
4. **Frontend (`frontend/`)**:
   - Interacts with the API, utilizing browser cookies for automatic session management.

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- A Pinecone account and API key.
- A Groq account and API key.

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone <your-repo-url>
cd egy_Rag
pip install -r requirements.txt
```

### 3. Configuration
Copy the `.env.example` file to create your `.env` configuration:
```bash
cp .env.example .env
```
Fill in your API keys in the `.env` file:
```ini
GROQ_API_KEY="your_groq_key"
PINECONE_API_KEY="your_pinecone_key"
```
*(The default Pinecone region `us-east-1` and cloud `aws` are pre-configured).*

### 4. Knowledge Base Setup
Place your source PDF document in the `/pdf` directory.
Run the ingestion script. This is a **one-time operation**. It will download the embedding model locally (~440MB), parse the PDF, generate embeddings, and upload them to Pinecone:
```bash
python ingest.py
```

### 5. Run the Server
Start the FastAPI server using Uvicorn:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
- **Web UI:** `http://localhost:8000`
- **Swagger API Docs:** `http://localhost:8000/docs`

## 🛠️ API Endpoints

- **`POST /ask`**: 
  - **Body:** `{"question": "Who was Cleopatra?"}`
  - **Description:** Returns a generated answer based on the knowledge base and the retrieved chunks. Automatically manages conversation history via a `session_id` cookie.
- **`POST /clear`**: 
  - **Description:** Clears the conversation memory for the current session.
- **`GET /health`**: 
  - **Description:** Returns the API health status.

## 📁 Repository Structure
```text
egy_Rag/
├── agent.py            # AI logic, prompt engineering, memory, query rewriting
├── config.py           # Centralized configuration (Pydantic settings)
├── embeddings.py       # Local HuggingFace BGE embedding generation
├── ingest.py           # Script to chunk PDF and populate Pinecone
├── main.py             # FastAPI application entry point
├── retriever.py        # Connects to Pinecone for vector similarity search
├── routers/            # FastAPI route definitions (/ask, /health)
├── frontend/           # HTML/CSS/JS for the Web UI
├── requirements.txt    # Python dependencies
└── .env.example        # Template for environment variables
```
