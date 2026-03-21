from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ingestion.build_index import build_index
from ingestion.sec_ingest import ingest_filings
from rag.qa_chain import answer_question

app = FastAPI(title="AI Financial Research Assistant", version="0.1.0")


class IngestRequest(BaseModel):
    ticker: str = Field(..., description="Ticker symbol, example: AAPL")
    max_filings: int = Field(default=3, ge=1, le=20)


class AskRequest(BaseModel):
    question: str
    ticker: str | None = None
    top_k: int = Field(default=5, ge=1, le=20)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
def ingest(payload: IngestRequest) -> dict:
    try:
        filings = ingest_filings(payload.ticker, payload.max_filings)
        chunk_count = build_index()
        return {
            "message": "Ingestion and indexing completed",
            "ticker": payload.ticker.upper(),
            "filings_ingested": len(filings),
            "chunks_indexed": chunk_count,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/ask")
def ask(payload: AskRequest) -> dict:
    try:
        result = answer_question(
            question=payload.question,
            ticker=payload.ticker,
            k=payload.top_k,
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

