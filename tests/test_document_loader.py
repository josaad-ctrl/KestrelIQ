import pytest

from app.config import BASE_DIR
from app.document_loader import load_policies, parse_document


def test_supplied_corpus_and_exact_source_spans():
    sections = load_policies(BASE_DIR / "policy")
    assert len(sections) == 48
    assert len({section.doc_id for section in sections}) == 10
    assert len({section.chunk_id for section in sections}) == 48
    for section in sections:
        source = (BASE_DIR / "policy" / f"{section.doc_id}.md").read_bytes().decode()
        assert source[section.source_start:section.source_end] == section.text
    entitlement = next(s for s in sections if s.chunk_id == "01_annual_leave_policy#3")
    assert entitlement.document_title == "Annual Leave Policy"
    assert entitlement.section_title == "Entitlement"
    assert "**20 working days**" in entitlement.text


def test_stable_order_and_exclusive_directory(tmp_path):
    (tmp_path / "policy").mkdir()
    for name in ["b", "a"]:
        (tmp_path / "policy" / f"{name}.md").write_text("# Policy\n## 1. Rule\nText\n")
    (tmp_path / "answer_key.md").write_text("Do not load this")
    assert [s.doc_id for s in load_policies(tmp_path / "policy")] == ["a", "b"]


def test_preserve_crlf_and_nested_headings(tmp_path):
    path = tmp_path / "policy.md"
    raw = "# Test\r\n## 1. Rule\r\n### Details\r\n- Exact **text**.\r\n"
    path.write_bytes(raw.encode())
    section, = parse_document(path)
    assert section.text == raw[raw.index("## 1."):]
    assert section.embedding_text == "Test\n" + section.text


@pytest.mark.parametrize("source", [
    "## 1. Rule\nText",  # missing document title
    "# Test\nText",  # missing sections
    "# Test\n## 1. Rule\nText\n## Other\nMore",  # malformed heading
    "# Test\n## 1. Rule\nText\n## 1. Again\nMore",  # duplicate ID
    "# Test\n## 0. Rule\nText",  # invalid number
    "# Test\n## 1. Rule\n",  # empty section
    "# First\n# Second\n## 1. Rule\nText",  # ambiguous document title
])
def test_reject_malformed_documents(tmp_path, source):
    path = tmp_path / "policy.md"
    path.write_text(source)
    with pytest.raises(ValueError):
        parse_document(path)


def test_empty_and_missing_directory(tmp_path):
    with pytest.raises(ValueError, match="no Markdown"):
        load_policies(tmp_path)
    with pytest.raises(ValueError, match="does not exist"):
        load_policies(tmp_path / "missing")
