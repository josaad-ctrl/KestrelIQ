"""Run the real Stage 03 smoke check: python -m app.check_embeddings."""

import json
from importlib.metadata import version
from time import perf_counter

import numpy as np

from app.config import get_settings
from app.document_loader import load_policies
from app.embeddings import EmbeddingEncoder, embed_corpus


def main() -> None:
    settings = get_settings()
    start = perf_counter()
    sections = load_policies(settings.policy_dir)
    encoder = EmbeddingEncoder(settings.embedding_model, threads=settings.embedding_threads, revision=settings.embedding_revision)
    model_loaded = perf_counter()
    lengths = encoder.token_lengths([section.embedding_text for section in sections])
    corpus = embed_corpus(sections, encoder)
    corpus_encoded = perf_counter()
    query = encoder.encode_query("What should I do when my work computer is stolen?")
    query_encoded = perf_counter()
    norms = np.linalg.norm(corpus.vectors, axis=1)
    import torch

    print(json.dumps({
        "model": settings.embedding_model,
        "model_revision": settings.embedding_revision,
        "device": str(encoder.model.device),
        "torch_version": torch.__version__,
        "torch_cuda_build": torch.version.cuda,
        "sentence_transformers_version": version("sentence-transformers"),
        "numpy_version": version("numpy"),
        "cpu_threads": settings.embedding_threads,
        "documents": len({section.doc_id for section in sections}),
        "sections": len(sections),
        "token_limit": encoder.max_tokens,
        "min_section_tokens": min(lengths),
        "max_section_tokens": max(lengths),
        "matrix_shape": list(corpus.vectors.shape),
        "matrix_dtype": str(corpus.vectors.dtype),
        "matrix_bytes": corpus.vectors.nbytes,
        "norm_range": [float(norms.min()), float(norms.max())],
        "query_shape": list(query.shape),
        "query_norm": float(np.linalg.norm(query)),
        "load_seconds": round(model_loaded - start, 4),
        "corpus_encode_seconds": round(corpus_encoded - model_loaded, 4),
        "query_encode_seconds": round(query_encoded - corpus_encoded, 4),
        "total_seconds": round(query_encoded - start, 4),
    }, indent=2))


if __name__ == "__main__":
    main()
