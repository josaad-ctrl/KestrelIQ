from unittest.mock import patch

import numpy as np
import pytest

from app.document_loader import PolicySection
from app.embeddings import EmbeddingEncoder, embed_corpus


class FakeModel:
    max_seq_length = 8

    def get_embedding_dimension(self):
        return 3

    def tokenizer(self, texts, **kwargs):
        assert kwargs["truncation"] is False
        return {"input_ids": [[0] * (len(text.split()) + 2) for text in texts]}

    def encode(self, texts, **kwargs):
        assert kwargs["normalize_embeddings"] is True
        return np.array([[1, 0, 0] for _ in texts], dtype=np.float64)


@pytest.fixture
def encoder():
    with patch("sentence_transformers.SentenceTransformer", return_value=FakeModel()) as loader:
        result = EmbeddingEncoder("test-model")
        loader.assert_called_once_with("test-model", device="cpu", trust_remote_code=False, revision=None)
    return result


def test_query_and_corpus_use_unit_float32_vectors(encoder):
    vectors = encoder.encode(["short policy", "another rule"])
    assert vectors.shape == (2, 3)
    assert vectors.dtype == np.float32
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1)
    np.testing.assert_array_equal(encoder.encode_query("question"), vectors[0])


@pytest.mark.parametrize("texts", [[], [""], [" \n"], [12], ["one two three four five six seven"]])
def test_invalid_or_oversized_inputs_never_reach_model(encoder, texts):
    with patch.object(encoder.model, "encode") as encode:
        with pytest.raises(ValueError):
            encoder.encode(texts)
        encode.assert_not_called()


@pytest.mark.parametrize("vectors", [
    [[0, 0, 0]], [[2, 0, 0]], [[float("nan"), 0, 0]], [[1, 0]],
])
def test_reject_invalid_vectors(encoder, vectors):
    with patch.object(encoder.model, "encode", return_value=vectors):
        with pytest.raises(ValueError):
            encoder.encode(["query"])


def test_preserve_row_order_and_readonly_matrix(encoder):
    sections = [PolicySection(name, "Title", "1", "Rule", "Text", 0, 4)
                for name in ["second", "first"]]
    corpus = embed_corpus(sections, encoder)
    assert [s.chunk_id for s in corpus.sections] == ["second#1", "first#1"]
    assert not corpus.vectors.flags.writeable
    with pytest.raises(ValueError, match="Duplicate"):
        embed_corpus([sections[0], sections[0]], encoder)


def test_long_question_segments_cover_full_question_without_truncation(encoder):
    question = "one two three four five six seven eight nine ten"
    with patch.object(encoder, "encode", wraps=encoder.encode) as encode:
        vectors = encoder.encode_query_segments(question)
    segments = encode.call_args.args[0]
    assert len(segments) > 1
    assert question.startswith(segments[0]) and question.endswith(segments[-1])
    assert all(length <= encoder.max_tokens for length in encoder.token_lengths(segments))
    assert vectors.shape == (len(segments), encoder.dimensions)


def test_short_question_segment_matches_original_vector(encoder):
    np.testing.assert_array_equal(encoder.encode_query_segments("short"), encoder.encode(["short"]))
