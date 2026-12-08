import numpy as np
import pytest

from app.document_loader import PolicySection
from app.embeddings import EmbeddedCorpus
from app.retriever import Retriever
from app.vector_store import VectorStore


def corpus(vectors):
    sections = tuple(PolicySection(f"doc{i}", "Title", "1", "Rule", "Text", 0, 4)
                     for i in range(len(vectors)))
    return EmbeddedCorpus(sections, np.asarray(vectors, dtype=np.float32))


def test_exact_cosines_stable_ties_and_metadata():
    store = VectorStore(corpus([[1, 0], [1, 0], [0, 1], [-1, 0]]))
    hits = store.search(np.array([1, 0]), top_k=10)
    assert [h.section.doc_id for h in hits] == ["doc0", "doc1", "doc2", "doc3"]
    assert [h.score for h in hits] == [1, 1, 0, -1]
    assert len(store.search(np.array([1, 0]), top_k=2)) == 2


def test_store_owns_readonly_copy():
    original = corpus([[1, 0]])
    store = VectorStore(original)
    original.vectors[0] = [0, 1]
    assert store.search(np.array([1, 0]), 1)[0].score == 1
    assert not store.vectors.flags.writeable


def test_segment_search_can_retrieve_evidence_for_either_part():
    store = VectorStore(corpus([[1, 0], [0, 1], [-1, 0]]))
    hits = store.search_many(np.array([[1, 0], [0, 1]]), top_k=3)
    assert [h.section.doc_id for h in hits] == ["doc0", "doc1", "doc2"]
    assert [h.score for h in hits] == [1, 1, 0]


@pytest.mark.parametrize("query", [[0, 0], [2, 0], [1], [[1, 0]], [float("nan"), 0], [float("inf"), 0]])
def test_invalid_queries(query):
    with pytest.raises(ValueError):
        VectorStore(corpus([[1, 0]])).search(np.array(query), 1)


@pytest.mark.parametrize("k", [0, -1, True, 1.5, "2"])
def test_invalid_k(k):
    with pytest.raises(ValueError, match="top_k"):
        VectorStore(corpus([[1, 0]])).search(np.array([1, 0]), k)


@pytest.mark.parametrize("vectors", [[], [[0, 0]], [[2, 0]], [[float("nan"), 0]]])
def test_invalid_corpus_vectors(vectors):
    with pytest.raises(ValueError):
        VectorStore(corpus(vectors))


def test_misaligned_metadata_and_duplicate_ids():
    valid = corpus([[1, 0], [0, 1]])
    with pytest.raises(ValueError, match="align"):
        VectorStore(EmbeddedCorpus(valid.sections[:1], valid.vectors))
    with pytest.raises(ValueError, match="unique"):
        VectorStore(EmbeddedCorpus((valid.sections[0], valid.sections[0]), valid.vectors))


def test_retriever_reuses_encoder_and_supports_top_k_override():
    class Encoder:
        def __init__(self):
            self.questions = []

        def encode_query_segments(self, question):
            self.questions.append(question)
            return np.array([[1, 0]])

    encoder = Encoder()
    retriever = Retriever(encoder, VectorStore(corpus([[1, 0], [0, 1]])), top_k=1)
    question = "  Original question  "
    assert len(retriever.retrieve(question)) == 1
    assert len(retriever.retrieve(question, top_k=2)) == 2
    assert encoder.questions == [question, question]
    with pytest.raises(ValueError, match="top_k"):
        retriever.retrieve(question, top_k=0)
    assert encoder.questions == [question, question]
