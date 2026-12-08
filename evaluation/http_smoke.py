"""Development HTTP checks against a running server, never official evaluation.

Run: python -m evaluation.http_smoke
"""

import json
import time

import httpx

from app.config import get_settings
from app.document_loader import load_policies
from app.schemas import AskResponse

CASES = [
    ("supported-echo", "  May I give my password to someone on the IT team, and how long must it be?  ", True, ["06_it_equipment_and_security_policy#3"]),
    ("unsupported", "Does our insurance cover dental implants?", False, []),
    ("multi-document", "How many paid study days can I use for exams, and may I install any software I want on my work laptop?", True, ["07_learning_and_development_policy#3", "06_it_equipment_and_security_policy#5"]),
    ("one-character", "?", False, []),
    ("thousand-characters", "!" * 1000, False, []),
]


def main() -> None:
    settings = get_settings()
    sections = {s.chunk_id: s for s in load_policies(settings.policy_dir)}
    rows = []
    invalid_rows = []
    failed = False
    with httpx.Client(base_url=f"http://127.0.0.1:{settings.port}", timeout=55) as client:
        health = client.get("/health")
        health_ok = (health.status_code == 200 and health.json() == {"status": "ok"}
                     and health.headers.get("content-type") == "application/json")
        failed |= not health_ok
        for body in [{}, {"question": None}, {"question": 7}, {"question": " \n"}, {"question": "x" * 1001}]:
            response = client.post("/ask", json=body)
            checked = (response.status_code == 422 and set(response.json()) == {"error"}
                       and response.headers.get("content-type") == "application/json")
            failed |= not checked
            invalid_rows.append({"case": body, "status": response.status_code,
                                 "body": response.json(), "passed": checked})
        response = client.post("/ask", content=b'{"question":', headers={"Content-Type": "application/json"})
        checked = response.status_code == 422 and set(response.json()) == {"error"}
        failed |= not checked
        invalid_rows.append({"case": "malformed JSON", "status": response.status_code,
                             "body": response.json(), "passed": checked})
        for index, (case_id, question, answered, required) in enumerate(CASES):
            if index:
                time.sleep(5)
            start = time.perf_counter()
            row = {"id": case_id}
            try:
                response = client.post("/ask", json={"question": question})
                elapsed = time.perf_counter() - start
                row = {"id": case_id, "status": response.status_code, "seconds": round(elapsed, 4),
                       "body": response.json()}
                valid = AskResponse.model_validate(row["body"])
                cited = {f"{c.doc_id}#{c.section}" for c in valid.citations}
                checked = (response.status_code == 200 and valid.question == question
                           and valid.answered == answered and set(required) <= cited
                           and response.headers.get("content-type") == "application/json"
                           and elapsed < 60
                           and all(f"{c.doc_id}#{c.section}" in sections
                                   and c.quote in sections[f"{c.doc_id}#{c.section}"].text
                                   for c in valid.citations))
                row["contract_and_source_checks_passed"] = checked
            except Exception:
                checked = False
                row["error"] = "HTTP or response validation check failed"
                row["seconds"] = round(time.perf_counter() - start, 4)
                row["contract_and_source_checks_passed"] = False
            failed |= not checked
            rows.append(row)
    print(json.dumps({"official_evaluation": False, "semantic_review_required": True,
                      "health": {"status": health.status_code, "body": health.json(), "passed": health_ok},
                      "invalid_requests": invalid_rows, "cases": rows,
                      "all_checks_passed": not failed}, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
