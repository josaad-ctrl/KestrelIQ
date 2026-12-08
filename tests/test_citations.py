from dataclasses import replace

import pytest
from pydantic import ValidationError

from app.citations import CitationResolver, extract_evidence
from app.config import BASE_DIR
from app.document_loader import PolicySection, load_policies
from app.llm import InvalidGeneration
from app.schemas import AskResponse, PolicyResponse, REFUSAL_MESSAGE


@pytest.fixture
def section():
    text = "## 1. Rule\r\n- First **fact**.\r\n  Continued condition.\r\n- Second fact.\r\n\r\nParagraph fact.\r\n"
    return PolicySection("policy", "Policy", "1", "Rule", text, 100, 100 + len(text))


def test_excerpts_preserve_exact_source_spans_and_continuations(section):
    items = extract_evidence([section])
    assert [item.chunk_id for item in items] == ["policy#1:E01", "policy#1:E02", "policy#1:E03"]
    assert items[0].text == "- First **fact**.\r\n  Continued condition."
    for item in items:
        assert section.text[item.source_start - 100:item.source_end - 100] == item.text


def test_entire_corpus_resolves_to_exact_quotes():
    sections = load_policies(BASE_DIR / "policy")
    resolver = CitationResolver(sections)
    evidence = extract_evidence(sections)
    assert {f"{item.doc_id}#{item.section}" for item in evidence} == {s.chunk_id for s in sections}
    for item in evidence:
        result = PolicyResponse(answered=True, answer="Test claim", evidence_ids=[item.chunk_id])
        response = resolver.resolve("Question", result, [item])
        quote = response.citations[0]
        source = (BASE_DIR / "policy" / f"{quote.doc_id}.md").read_bytes().decode()
        assert quote.quote in source
        assert quote.section == item.section


def test_only_selected_excerpts_are_cited_in_selected_order(section):
    evidence = extract_evidence([section])
    result = PolicyResponse(answered=True, answer="Second and first", evidence_ids=[
        evidence[1].chunk_id, evidence[0].chunk_id])
    response = CitationResolver([section]).resolve("  Question  ", result, evidence)
    assert response.question == "  Question  "
    assert [c.quote for c in response.citations] == [evidence[1].text, evidence[0].text]
    assert set(response.model_dump()) == {"question", "answered", "answer", "citations"}
    assert set(response.citations[0].model_dump()) == {"doc_id", "section", "quote"}


@pytest.mark.parametrize("changes", [
    {"text": "Fabricated quotation"}, {"source_start": 0},
    {"source_end": 9999}, {"section": "99"}, {"doc_id": "other"},
    {"section_title": "Fake heading"}, {"document_title": "Fake policy"},
])
def test_tampered_source_cannot_be_cited(section, changes):
    item = replace(extract_evidence([section])[0], **changes)
    result = PolicyResponse(answered=True, answer="A", evidence_ids=[item.chunk_id])
    with pytest.raises(InvalidGeneration):
        CitationResolver([section]).resolve("Question", result, [item])


def test_unknown_or_duplicate_evidence(section):
    item = extract_evidence([section])[0]
    result = PolicyResponse(answered=True, answer="A", evidence_ids=["unknown"])
    resolver = CitationResolver([section])
    with pytest.raises(InvalidGeneration, match="unknown"):
        resolver.resolve("Question", result, [item])
    with pytest.raises(InvalidGeneration, match="Duplicate"):
        resolver.resolve("Question", result, [item, item])


def test_refusal_cannot_include_guess_or_citations(section):
    result = PolicyResponse(answered=False, answer="No evidence, but probably yes.", evidence_ids=[])
    response = CitationResolver([section]).resolve("Question", result, extract_evidence([section]))
    assert response.answer == REFUSAL_MESSAGE and response.citations == []
    with pytest.raises(ValidationError):
        AskResponse(question="Q", answered=True, answer="A", citations=[])
