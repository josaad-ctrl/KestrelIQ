"""Run the official CSV through HTTP, then export separately reviewed results.

python -m evaluation.evaluate run --output evaluation/official_run.json
python -m evaluation.evaluate export --run evaluation/official_run.json \
    --review evaluation/official_review.json --output results.csv

Serving code never imports this module or its review data.
"""

import argparse
import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

from app.config import BASE_DIR, get_settings
from app.document_loader import load_policies
from app.schemas import AskResponse

OUTCOMES = {"correct", "partially_correct", "incorrect", "correct_refusal", "wrong_refusal", "missed_refusal"}
COLUMNS = ["id", "question", "answered", "answer", "citations", "outcome", "notes"]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def questions(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["id", "question"]:
            raise ValueError("Input CSV must contain id,question")
        rows = list(reader)
    if (not rows or any(not row["id"] or not row["question"].strip() or len(row["question"]) > 1000 for row in rows)
            or len({row["id"] for row in rows}) != len(rows)):
        raise ValueError("Input CSV has invalid or duplicate questions")
    return rows


def validate_response(body: dict, question: str, sections: dict) -> AskResponse:
    response = AskResponse.model_validate(body)
    if response.question != question:
        raise ValueError("Question echo mismatch")
    for citation in response.citations:
        source = sections.get(f"{citation.doc_id}#{citation.section}")
        if source is None or not citation.quote.strip() or citation.quote not in source.text:
            raise ValueError("Citation provenance check failed")
    return response


def save(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def run(args) -> None:
    if args.output.exists():
        raise ValueError("Run output already exists; choose a new path to preserve evidence")
    settings = get_settings()
    sections = {s.chunk_id: s for s in load_policies(settings.policy_dir)}
    rows = questions(args.questions)
    report = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "base_url": args.base_url, "input_sha256": digest(args.questions),
        "policy_sha256": {p.name: digest(p) for p in sorted(settings.policy_dir.glob("*.md"))},
        "runtime_sha256": {p.relative_to(BASE_DIR).as_posix(): digest(p) for p in sorted((BASE_DIR / "app").glob("*.py"))},
        "model": settings.llm_model, "top_k": settings.top_k,
        "embedding_model": settings.embedding_model, "embedding_revision": settings.embedding_revision,
        "spacing_seconds": args.spacing, "max_http_attempts": args.attempts,
        "review_status": "pending; validity is not semantic correctness", "rows": [],
    }
    failed = 0
    with httpx.Client(base_url=args.base_url, timeout=55) as client:
        health = client.get("/health")
        if health.status_code != 200 or health.json() != {"status": "ok"}:
            raise ValueError("Service is not healthy")
        save(args.output, report)
        for index, row in enumerate(rows):
            if index:
                time.sleep(args.spacing)
            attempts = []
            valid = False
            for attempt in range(args.attempts):
                if attempt:
                    time.sleep(10)  # One explicit later HTTP retry; never retry semantic grades.
                start = time.perf_counter()
                item = {"http_status": None, "body": None}
                try:
                    result = client.post("/ask", json={"question": row["question"]})
                    item["http_status"] = result.status_code
                    item["content_type"] = result.headers.get("content-type")
                    try:
                        item["body"] = result.json()
                    except ValueError:
                        item["error"] = "Non-JSON response"
                    item["seconds"] = round(time.perf_counter() - start, 6)
                    if result.status_code == 200:
                        try:
                            validate_response(item["body"], row["question"], sections)
                            valid = item["content_type"] == "application/json" and item["seconds"] < 60
                        except (ValueError, TypeError):
                            item["error"] = "Response contract or citation check failed"
                except httpx.RequestError:
                    item["error"] = "HTTP transport failure"
                    item["seconds"] = round(time.perf_counter() - start, 6)
                attempts.append(item)
                if valid or (item["http_status"] is not None and item["http_status"] < 500):
                    break
            report["rows"].append({**row, "attempts": attempts, "contract_and_citations_valid": valid})
            failed += not valid
            save(args.output, report)
            print(f"Question {row['id']}: HTTP {attempts[-1]['http_status']}, {attempts[-1]['seconds']:.2f}s, valid={valid}", flush=True)
    report["completed_utc"] = datetime.now(timezone.utc).isoformat()
    save(args.output, report)
    print(json.dumps({"questions": len(rows), "valid_http_responses": len(rows) - failed,
                      "technical_failures": failed, "semantic_review": "required"}))
    if failed:
        raise SystemExit(1)


def export(args) -> None:
    report = json.loads(args.run.read_text())
    review = json.loads(args.review.read_text())
    if review.get("run_sha256") != digest(args.run):
        raise ValueError("Review does not match the exact raw run")
    expected = questions(args.questions)
    if [(r["id"], r["question"]) for r in report["rows"]] != [(r["id"], r["question"]) for r in expected]:
        raise ValueError("Run rows do not exactly match the input CSV")
    if report["input_sha256"] != digest(args.questions):
        raise ValueError("Evaluation input has changed")
    settings = get_settings()
    if report["policy_sha256"] != {p.name: digest(p) for p in sorted(settings.policy_dir.glob("*.md"))}:
        raise ValueError("Policy sources have changed since evaluation")
    sections = {s.chunk_id: s for s in load_policies(settings.policy_dir)}
    grades = {g["id"]: g for g in review["grades"]}
    if len(grades) != len(review["grades"]) or set(grades) != {r["id"] for r in expected}:
        raise ValueError("Every question needs exactly one review")
    output = []
    for row in report["rows"]:
        grade = grades[row["id"]]
        outcome, notes = grade["outcome"], grade["notes"]
        if outcome not in OUTCOMES or not isinstance(notes, str):
            raise ValueError("Invalid review outcome or notes")
        if outcome not in {"correct", "correct_refusal"} and not notes.strip():
            raise ValueError("Failure outcomes require notes")
        entry = {"id": row["id"], "question": row["question"], "answered": "", "answer": "", "citations": "",
                 "outcome": outcome, "notes": notes}
        final = row["attempts"][-1]
        if row["contract_and_citations_valid"]:
            response = validate_response(final["body"], row["question"], sections)
            if outcome in {"correct", "partially_correct", "missed_refusal"} and not response.answered:
                raise ValueError("Answer outcome conflicts with API answered flag")
            if outcome in {"correct_refusal", "wrong_refusal"} and response.answered:
                raise ValueError("Refusal outcome conflicts with API answered flag")
            entry.update(answered=str(response.answered).lower(), answer=response.answer,
                         citations=";".join(dict.fromkeys(f"{c.doc_id}#{c.section}" for c in response.citations)))
        elif outcome != "incorrect" or not notes.strip():
            raise ValueError("Unrecoverable technical failure must be incorrect with notes")
        output.append(entry)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(output)
    correct = sum(row["outcome"] == "correct" for row in output)
    refused = sum(row["outcome"] == "correct_refusal" for row in output)
    print(json.dumps({"correct_answers": correct, "correct_refusals": refused,
                      "failures": len(output) - correct - refused,
                      "accuracy_percent": round((correct + refused) / len(output) * 100, 2)}))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    runner = commands.add_parser("run")
    runner.add_argument("--questions", type=Path, default=BASE_DIR / "evaluation/test_questions.csv")
    runner.add_argument("--base-url", default=f"http://127.0.0.1:{get_settings().port}")
    runner.add_argument("--output", type=Path, required=True)
    runner.add_argument("--spacing", type=float, default=5)
    runner.add_argument("--attempts", type=int, choices=[1, 2], default=2)
    reviewer = commands.add_parser("export")
    reviewer.add_argument("--questions", type=Path, default=BASE_DIR / "evaluation/test_questions.csv")
    reviewer.add_argument("--run", type=Path, required=True)
    reviewer.add_argument("--review", type=Path, required=True)
    reviewer.add_argument("--output", type=Path, default=BASE_DIR / "results.csv")
    args = parser.parse_args()
    if args.command == "run":
        if not 5 <= args.spacing <= 60:
            parser.error("spacing must be between 5 and 60 seconds")
        run(args)
    else:
        export(args)


if __name__ == "__main__":
    main()
