from dotenv import load_dotenv

from rag.llm_local import get_chat_model
from rag.retriever import retrieve_context


def answer_question(
    question: str,
    ticker: str | None = None,
    k: int = 5,
    persist_dir: str = "data/chroma_db",
) -> dict:
    load_dotenv()

    docs = retrieve_context(
        question=question,
        ticker=ticker,
        k=k,
        persist_dir=persist_dir,
    )
    context = "\n\n".join(doc.page_content[:1800] for doc in docs)
    citations = [
        {
            "ticker": doc.metadata.get("ticker"),
            "form_type": doc.metadata.get("form_type"),
            "accession": doc.metadata.get("accession"),
            "source_file": doc.metadata.get("source_file"),
            "chunk_id": doc.metadata.get("chunk_id"),
        }
        for doc in docs
    ]

    llm = get_chat_model()
    prompt = f"""
You are a financial research assistant.
Answer ONLY from the context below.
If context is insufficient, say that clearly.
Keep the answer concise and factual.

Question:
{question}

Context:
{context}
"""
    if llm is None:
        answer = (
            "[Retrieval-only mode — no LLM configured]\n\n"
            "Top matching excerpts:\n\n"
            + "\n\n---\n\n".join(doc.page_content[:1200] for doc in docs[:3])
        )
        return {
            "answer": answer,
            "citations": citations,
            "mode": "retrieval_only",
        }

    response = llm.invoke(prompt)
    return {
        "answer": response.content,
        "citations": citations,
        "mode": "llm",
    }

