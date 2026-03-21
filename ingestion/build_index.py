import argparse
from pathlib import Path

from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from rag.embeddings import get_embeddings


def _parse_metadata_from_filename(path: Path) -> tuple[str, str, str]:
    # Expected format: TICKER__FORM__ACCESSION.txt
    stem = path.stem
    parts = stem.split("__")
    if len(parts) >= 3:
        return parts[0], parts[1], parts[2]
    return "UNKNOWN", "UNKNOWN", stem


def build_index(
    parsed_dir: str = "data/sec_filings/parsed",
    persist_dir: str = "data/chroma_db",
    chunk_size: int = 1200,
    chunk_overlap: int = 200,
) -> int:
    load_dotenv()

    source_dir = Path(parsed_dir)
    if not source_dir.exists():
        raise FileNotFoundError(f"Parsed filings directory not found: {parsed_dir}")

    text_files = sorted(source_dir.glob("*.txt"))
    if not text_files:
        return 0

    docs: list[Document] = []
    for file_path in text_files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        ticker, form_type, accession = _parse_metadata_from_filename(file_path)
        docs.append(
            Document(
                page_content=text,
                metadata={
                    "ticker": ticker,
                    "form_type": form_type,
                    "accession": accession,
                    "source_file": str(file_path),
                },
            )
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = idx

    embeddings = get_embeddings()
    Path(persist_dir).mkdir(parents=True, exist_ok=True)
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir,
    )
    vector_store.persist()
    return len(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Chroma vector index from parsed filings.")
    parser.add_argument("--parsed-dir", default="data/sec_filings/parsed")
    parser.add_argument("--persist-dir", default="data/chroma_db")
    parser.add_argument("--chunk-size", type=int, default=1200)
    parser.add_argument("--chunk-overlap", type=int, default=200)
    args = parser.parse_args()

    chunk_count = build_index(
        parsed_dir=args.parsed_dir,
        persist_dir=args.persist_dir,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    print(f"Indexed {chunk_count} chunks into {args.persist_dir}")


if __name__ == "__main__":
    main()
