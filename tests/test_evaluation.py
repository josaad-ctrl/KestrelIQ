import csv
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.config import BASE_DIR, get_settings
from evaluation.evaluate import digest, export, questions


def fixture_files(tmp_path, answered=True, valid=True):
    source = tmp_path / "questions.csv"
    source.write_text('id,question\n1,"Question, exactly?"\n')
    run_path = tmp_path / "run.json"
    policy_dir = get_settings().policy_dir
    body = {"question": "Question, exactly?", "answered": answered,
            "answer": "A" if answered else "Not covered", "citations": []}
    if answered:
        text = "A medical certificate from a registered medical practitioner is required for any absence of **more than 2 consecutive working days**."
        body["citations"] = [{"doc_id": "02_sick_leave_policy", "section": "3", "quote": text}]
    run_path.write_text(json.dumps({
        "input_sha256": digest(source),
        "policy_sha256": {p.name: digest(p) for p in sorted(policy_dir.glob("*.md"))},
        "rows": [{"id": "1", "question": "Question, exactly?", "contract_and_citations_valid": valid,
                  "attempts": [{"http_status": 200 if valid else 500, "seconds": 1,
                                "body": body if valid else {"error": "Provider failed"}}]}],
    }))
    review_path = tmp_path / "review.json"
    grade = {"id": "1", "outcome": "correct" if answered else "correct_refusal", "notes": "Source reviewed"}
    review_path.write_text(json.dumps({"run_sha256": digest(run_path), "grades": [grade]}))
    return SimpleNamespace(run=run_path, review=review_path, questions=source, output=tmp_path / "results.csv")


def test_export_uses_actual_fields_and_exact_csv_question(tmp_path):
    args = fixture_files(tmp_path)
    export(args)
    with args.output.open(newline="") as handle:
        row, = list(csv.DictReader(handle))
    assert list(row) == ["id", "question", "answered", "answer", "citations", "outcome", "notes"]
    assert row["question"] == "Question, exactly?"
    assert row["answered"] == "true" and row["citations"] == "02_sick_leave_policy#3"


def test_review_is_bound_to_exact_raw_run(tmp_path):
    args = fixture_files(tmp_path)
    args.run.write_text(args.run.read_text() + "\n")
    with pytest.raises(ValueError, match="exact raw run"):
        export(args)


def test_review_cannot_label_refusal_as_correct_answer(tmp_path):
    args = fixture_files(tmp_path, answered=False)
    review = json.loads(args.review.read_text())
    review["grades"][0]["outcome"] = "correct"
    args.review.write_text(json.dumps(review))
    with pytest.raises(ValueError, match="answered flag"):
        export(args)


def test_technical_failure_never_fabricates_boolean_or_answer(tmp_path):
    args = fixture_files(tmp_path, valid=False)
    review = json.loads(args.review.read_text())
    review["grades"][0].update(outcome="incorrect", notes="Unrecoverable HTTP 500; no answer returned.")
    args.review.write_text(json.dumps(review))
    export(args)
    with args.output.open(newline="") as handle:
        row, = list(csv.DictReader(handle))
    assert row["answered"] == row["answer"] == row["citations"] == ""
    assert row["outcome"] == "incorrect"


def test_official_csv_has_fifteen_unique_questions():
    rows = questions(BASE_DIR / "evaluation/test_questions.csv")
    assert [row["id"] for row in rows] == [str(n) for n in range(1, 16)]
