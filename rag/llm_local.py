"""Local / free LLM via Ollama (no API key). Optional paid OpenAI."""

from __future__ import annotations

import os

from dotenv import load_dotenv


def get_chat_model():
    load_dotenv()
    backend = (os.getenv("LLM_BACKEND") or "ollama").strip().lower()

    if backend == "openai":
        from langchain_openai import ChatOpenAI

        model = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
        return ChatOpenAI(model=model, temperature=0)

    if backend == "ollama":
        from langchain_ollama import ChatOllama

        model = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        return ChatOllama(model=model, base_url=base_url, temperature=0)

    if backend in ("none", "retrieval", "retrieval_only"):
        return None

    raise ValueError(
        f"Unknown LLM_BACKEND={backend!r}. Use: ollama | openai | none"
    )
