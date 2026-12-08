"""Three real, sequential development requests; never the official evaluation.

Run: HF_HUB_OFFLINE=1 python -m evaluation.generation_smoke
"""

import asyncio
import json
from importlib.metadata import version
from time import perf_counter

from app.assistant import PolicyAssistant
from app.config import get_settings, get_gemini_api_key
from app.document_loader import load_policies
from app.embeddings import EmbeddingEncoder, embed_corpus
from app.llm import GeminiGenerator, GenerationError
from app.retriever import Retriever
from app.vector_store import VectorStore

CASES = [
    ("supported", "May I give my password to someone on the IT team, and how long must it be?"),
    ("unsupported", "Does our insurance cover dental implants?"),
    ("multi-document", "How many paid study days can I use for exams, and may I install any software I want on my work laptop?"),
]


async def run(assistant: PolicyAssistant) -> tuple[list[dict], bool]:
    rows = []
    failed = False
    for index, (case_id, question) in enumerate(CASES):
        if index:
            await asyncio.sleep(5)  # Account limits vary; do not burst requests.
        began = perf_counter()
        try:
            draft = await assistant.ask(question)
            rows.append({
                "id": case_id, "question": question,
                "response": draft.response.model_dump(),
                "selected_sources": [{"evidence_id": s.chunk_id, "text": s.text}
                                     for s in draft.evidence if s.chunk_id in draft.response.evidence_ids],
                "seconds": round(perf_counter() - began, 4),
            })
        except GenerationError as exc:
            failed = True
            rows.append({"id": case_id, "question": question, "error": str(exc),
                         "seconds": round(perf_counter() - began, 4)})
    return rows, failed


async def main() -> None:
    settings = get_settings()
    get_gemini_api_key()  # Fail before loading the model if no key is configured.
    start = perf_counter()
    encoder = EmbeddingEncoder(settings.embedding_model, settings.embedding_threads, settings.embedding_revision)
    store = VectorStore(embed_corpus(load_policies(settings.policy_dir), encoder))
    generator = GeminiGenerator.from_settings(settings)
    assistant = PolicyAssistant(Retriever(encoder, store, settings.top_k), generator,
                                timeout=settings.request_timeout)
    startup = perf_counter() - start
    try:
        rows, failed = await run(assistant)
    finally:
        await generator.aclose()
    print(json.dumps({"model": settings.llm_model, "sdk_version": version("google-genai"),
                      "startup_seconds": round(startup, 4), "top_k": settings.top_k,
                      "official_evaluation": False, "cases": rows}, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
