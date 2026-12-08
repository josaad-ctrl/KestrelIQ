"""Development retrieval checks only; not official API answer evaluation.

Run: python -m evaluation.check_retrieval
"""

import json
from time import perf_counter

from app.config import BASE_DIR, get_settings
from app.document_loader import load_policies
from app.embeddings import EmbeddingEncoder, embed_corpus
from app.retriever import Retriever
from app.vector_store import VectorStore


def main() -> None:
    settings = get_settings()
    cases = json.loads((BASE_DIR / "evaluation/retrieval_dev.json").read_text())
    start = perf_counter()
    encoder = EmbeddingEncoder(settings.embedding_model, settings.embedding_threads, settings.embedding_revision)
    store = VectorStore(embed_corpus(load_policies(settings.policy_dir), encoder))
    known_ids = {section.chunk_id for section in store.sections}
    if any(not set(case["required"]) <= known_ids for case in cases):
        raise ValueError("Development evidence refers to unknown policy sections")
    retriever = Retriever(encoder, store, top_k=settings.top_k)
    loaded = perf_counter()
    rows = []
    for case in cases:
        began = perf_counter()
        hits = retriever.retrieve(case["question"], top_k=9)
        elapsed = perf_counter() - began
        rows.append({
            **case,
            "hits": [{"chunk_id": h.section.chunk_id, "score": round(h.score, 6)} for h in hits],
            "retrieval_seconds": round(elapsed, 6),
        })
    supported = [r for r in rows if r["required"]]
    summary = {}
    for k in (3, 6, 9):
        found = [set(h["chunk_id"] for h in row["hits"][:k]) for row in supported]
        required_total = sum(len(row["required"]) for row in supported)
        found_total = sum(len(set(row["required"]) & ids) for row, ids in zip(supported, found))
        complete = sum(set(row["required"]) <= ids for row, ids in zip(supported, found))
        multi = [(row, ids) for row, ids in zip(supported, found) if len(row["required"]) > 1]
        summary[str(k)] = {
            "required_sections_found": found_total,
            "required_sections_total": required_total,
            "section_recall": round(found_total / required_total, 4),
            "fully_covered_questions": complete,
            "supported_questions": len(supported),
            "fully_covered_multi_document_questions": sum(set(r["required"]) <= ids for r, ids in multi),
            "multi_document_questions": len(multi),
            "missing": [{"id": r["id"], "sections": sorted(set(r["required"]) - ids)}
                        for r, ids in zip(supported, found) if not set(r["required"]) <= ids],
        }
    print(json.dumps({
        "description": "Development retrieval only; no official questions, generation or refusal grading",
        "configured_top_k": settings.top_k,
        "model": settings.embedding_model,
        "sections": len(store.sections),
        "startup_seconds": round(loaded - start, 4),
        "summary": summary,
        "cases": rows,
    }, indent=2))


if __name__ == "__main__":
    main()
