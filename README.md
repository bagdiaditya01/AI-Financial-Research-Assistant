# AI Financial Research Assistant (LLM + RAG)

An AI-powered financial research assistant that ingests SEC filings, converts them into vector embeddings, and answers questions using Retrieval-Augmented Generation (RAG).

## Architecture

High-level data flow: SEC EDGAR → ingestion & parsing → chunking & embeddings → **ChromaDB** → RAG (retrieve + LLM) → **FastAPI**.

![Architecture diagram](docs/architecture.png)

## Tech Stack

- Python, LangChain, ChromaDB, FastAPI
- **Default (no paid APIs — Option A):** **Ollama** for both embeddings and chat (or `LLM_BACKEND=none` for retrieval-only excerpts)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Free path (recommended — $0 APIs)

1. Install [Ollama](https://ollama.com).

2. Pull embedding + chat models (defaults match `.env.example`):

   ```bash
   ollama pull nomic-embed-text
   ollama pull llama3.2
   ```

3. In `.env`, use defaults: `EMBEDDING_BACKEND=ollama`, `LLM_BACKEND=ollama`.

**Alternative — embeddings:** `EMBEDDING_BACKEND=huggingface` uses a local CPU model (needs `sentence-transformers` from `requirements.txt`; first run downloads weights). If you see Hugging Face cache/token errors, fix `~/.cache/huggingface/` or use Ollama embeddings instead.

**No LLM:** set `LLM_BACKEND=none` — `/ask` returns top retrieved excerpts only (still needs embeddings for search).

### Option A — run checklist

1. Install and **start** the Ollama app (menu bar should show it’s running).
2. Pull models: `ollama pull nomic-embed-text` and `ollama pull llama3.2`
3. Ensure `.env` has `EMBEDDING_BACKEND=ollama` and `LLM_BACKEND=ollama` (see `.env.example`).
4. Ingest → index → API:
   ```bash
   python -m ingestion.sec_ingest --ticker AAPL --max-filings 3
   python -m ingestion.build_index
   uvicorn api.main:app --reload
   ```

### Optional: OpenAI (paid)

Set `EMBEDDING_BACKEND=openai` and/or `LLM_BACKEND=openai` and add `OPENAI_API_KEY` in `.env`.

## Project Flow

1. Ingest SEC filings and parse text.
2. Build Chroma index from parsed text.
3. Retrieve relevant chunks.
4. Generate grounded answer (Ollama local LLM) or show excerpts only.

## Run Ingestion

```bash
python -m ingestion.sec_ingest --ticker <ticker> --max-filings 3
python -m ingestion.build_index
```

## Run API

```bash
uvicorn api.main:app --reload
```

## API Endpoints

- `GET /health`
- `POST /ingest`
- `POST /ask`

### Ingest Example

```bash
curl -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"ticker":"AAPL","max_filings":3}'
```

### Ask Example

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What are major business risks?","ticker":"AAPL","top_k":5}'
```

## Embedding backend: Ollama instead of Hugging Face

If you prefer one tool for both embed + chat:

```env
EMBEDDING_BACKEND=ollama
```

Then: `ollama pull nomic-embed-text` and ensure Ollama is running.

## Notes

- SEC ingestion uses public endpoints; use a compliant `User-Agent` in `sec_pipeline/` modules.
- Rebuild the Chroma index if you change `EMBEDDING_BACKEND` or embedding model.
