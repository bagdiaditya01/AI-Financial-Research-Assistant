from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma

from rag.embeddings import get_embeddings


def get_vector_store(persist_dir: str = "data/chroma_db") -> Chroma:
    load_dotenv()
    embeddings = get_embeddings()
    return Chroma(persist_directory=persist_dir, embedding_function=embeddings)


def retrieve_context(
    question: str,
    ticker: str | None = None,
    k: int = 5,
    persist_dir: str = "data/chroma_db",
):
    vector_store = get_vector_store(persist_dir=persist_dir)
    search_kwargs = {"k": k}
    if ticker:
        search_kwargs["filter"] = {"ticker": ticker.upper()}
    retriever = vector_store.as_retriever(search_kwargs=search_kwargs)
    return retriever.get_relevant_documents(question)

