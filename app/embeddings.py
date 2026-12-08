"""Local CPU embeddings with explicit length and vector validation."""

from dataclasses import dataclass
from typing import Sequence
from threading import Lock

import numpy as np

from app.document_loader import PolicySection


class EmbeddingEncoder:
    """Load one model per instance; reuse this instance for corpus and queries."""

    def __init__(self, model_name: str, threads: int = 2, revision: str | None = None):
        import torch
        from sentence_transformers import SentenceTransformer

        torch.set_num_threads(threads)
        self.model = SentenceTransformer(model_name, device="cpu", trust_remote_code=False, revision=revision)
        self.model_name = model_name
        self.revision = revision
        self._encode_lock = Lock()
        self.max_tokens = self.model.max_seq_length
        self.dimensions = self.model.get_embedding_dimension()
        if not self.dimensions or self.max_tokens < 1:
            raise ValueError("Embedding model has invalid dimensions or token limit")

    def token_lengths(self, texts: Sequence[str]) -> list[int]:
        """Count actual word pieces including special tokens, without truncation."""
        tokens = self.model.tokenizer(
            list(texts), add_special_tokens=True, padding=False, truncation=False, verbose=False,
        )
        return [len(ids) for ids in tokens["input_ids"]]

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        if not texts or any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("Embedding inputs must be nonempty strings")
        lengths = self.token_lengths(texts)
        if any(length > self.max_tokens for length in lengths):
            raise ValueError("Embedding input exceeds model token limit; split it before encoding")
        with self._encode_lock:
            vectors = np.asarray(self.model.encode(
                list(texts), batch_size=16, convert_to_numpy=True,
                normalize_embeddings=True, show_progress_bar=False,
            ), dtype=np.float32)
        if vectors.shape != (len(texts), self.dimensions) or not np.isfinite(vectors).all():
            raise ValueError("Embedding model returned invalid vectors")
        if not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5):
            raise ValueError("Embedding vectors must have unit length")
        return vectors

    def encode_query(self, question: str) -> np.ndarray:
        """Return the same normalized representation used for policy sections."""
        return self.encode([question])[0]

    def encode_query_segments(self, question: str) -> np.ndarray:
        """Search long questions without silently discarding their final tokens."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question must be a nonblank string")
        if self.token_lengths([question])[0] <= self.max_tokens:
            return self.encode([question])
        segments = []
        start = 0
        while start < len(question):
            low, high, end = start + 1, len(question), start
            while low <= high:
                middle = (low + high) // 2
                if self.token_lengths([question[start:middle]])[0] <= self.max_tokens:
                    end, low = middle, middle + 1
                else:
                    high = middle - 1
            if end == start:
                raise ValueError("Embedding model cannot encode a query segment")
            segment = question[start:end]
            if segment.strip():
                segments.append(segment)
            if end == len(question):
                break
            overlap = min(32, (end - start) // 4)
            start = max(start + 1, end - overlap)
        return self.encode(segments)


@dataclass(frozen=True)
class EmbeddedCorpus:
    sections: tuple[PolicySection, ...]
    vectors: np.ndarray


def embed_corpus(sections: Sequence[PolicySection], encoder: EmbeddingEncoder) -> EmbeddedCorpus:
    """Keep metadata aligned with matrix rows and prevent accidental mutation."""
    ordered_sections = tuple(sections)
    if len({section.chunk_id for section in ordered_sections}) != len(ordered_sections):
        raise ValueError("Duplicate chunk IDs cannot be embedded")
    vectors = encoder.encode([section.embedding_text for section in ordered_sections])
    vectors.setflags(write=False)
    return EmbeddedCorpus(sections=ordered_sections, vectors=vectors)
