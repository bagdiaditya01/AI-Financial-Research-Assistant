"""
Embedding backends for Chroma (must match between index build and retrieval).

Free / local options (no paid APIs):
- huggingface: sentence-transformers model (downloads once, runs on CPU)
- ollama: requires Ollama running + `ollama pull nomic-embed-text` (or your chosen model)

Paid (optional):
- openai: OpenAIEmbeddings (needs OPENAI_API_KEY + quota)

Set EMBEDDING_BACKEND in .env (default: ollama — free local, no Hugging Face hub).
"""

from __future__ import annotations

import os

from dotenv import load_dotenv


def get_embeddings():
    load_dotenv()
    backend = (os.getenv("EMBEDDING_BACKEND") or "ollama").strip().lower()

    if backend == "openai":
        from langchain_openai import OpenAIEmbeddings

        model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        return OpenAIEmbeddings(model=model)

    if backend == "ollama":
        from langchain_ollama import OllamaEmbeddings

        model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        return OllamaEmbeddings(model=model, base_url=base_url)

    if backend == "huggingface":
        from langchain_community.embeddings import HuggingFaceEmbeddings

        model_name = os.getenv(
            "HF_EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
        return HuggingFaceEmbeddings(model_name=model_name)

    raise ValueError(
        f"Unknown EMBEDDING_BACKEND={backend!r}. "
        "Use: huggingface | ollama | openai"
    )
