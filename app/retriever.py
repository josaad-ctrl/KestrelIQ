"""Embed a question and retrieve original policy sections in relevance order."""

from app.embeddings import EmbeddingEncoder
from app.vector_store import SearchHit, VectorStore


class Retriever:
    def __init__(self, encoder: EmbeddingEncoder, store: VectorStore, top_k: int = 9):
        if type(top_k) is not int or top_k < 1:
            raise ValueError("top_k must be a positive integer")
        self.encoder = encoder
        self.store = store
        self.top_k = top_k

    def retrieve(self, question: str, top_k: int | None = None) -> list[SearchHit]:
        k = self.top_k if top_k is None else top_k
        if type(k) is not int or k < 1:
            raise ValueError("top_k must be a positive integer")
        return self.store.search_many(self.encoder.encode_query_segments(question), k)
