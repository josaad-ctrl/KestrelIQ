"""Exact cosine search over normalized vectors; no external database required."""

from dataclasses import dataclass

import numpy as np

from app.document_loader import PolicySection
from app.embeddings import EmbeddedCorpus


@dataclass(frozen=True)
class SearchHit:
    section: PolicySection
    score: float


class VectorStore:
    def __init__(self, corpus: EmbeddedCorpus):
        vectors = np.array(corpus.vectors, dtype=np.float32, copy=True)
        if (vectors.ndim != 2 or not vectors.shape[0] or not vectors.shape[1]
                or len(corpus.sections) != vectors.shape[0]):
            raise ValueError("Corpus metadata and vector dimensions must align")
        if len({s.chunk_id for s in corpus.sections}) != len(corpus.sections):
            raise ValueError("Corpus chunk IDs must be unique")
        if not np.isfinite(vectors).all() or not np.allclose(
            np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5,
        ):
            raise ValueError("Corpus vectors must be finite and normalized")
        vectors.setflags(write=False)
        self.vectors = vectors
        self.sections = tuple(corpus.sections)

    def search(self, query: np.ndarray, top_k: int) -> list[SearchHit]:
        query = np.asarray(query, dtype=np.float32)
        if query.shape != (self.vectors.shape[1],):
            raise ValueError("Query vector must be finite and match corpus dimensions")
        return self.search_many(query[None, :], top_k)

    def search_many(self, queries: np.ndarray, top_k: int) -> list[SearchHit]:
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer")
        queries = np.asarray(queries, dtype=np.float32)
        if (queries.ndim != 2 or not queries.shape[0]
                or queries.shape[1] != self.vectors.shape[1]
                or not np.isfinite(queries).all()):
            raise ValueError("Query vectors must be finite and match corpus dimensions")
        if not np.allclose(np.linalg.norm(queries, axis=1), 1.0, atol=1e-5):
            raise ValueError("Query vectors must be normalized")
        # A section's best cosine across segments preserves relevance to any part.
        scores = (self.vectors @ queries.T).max(axis=1)
        # Stable sorting breaks ties by the deterministic corpus row order.
        indices = np.argsort(-scores, kind="stable")[:top_k]
        return [SearchHit(self.sections[int(i)], float(scores[i])) for i in indices]
