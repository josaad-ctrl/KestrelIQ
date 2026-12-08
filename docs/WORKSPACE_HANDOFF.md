# Complete KestrelIQ workspace handoff

Prepared 8 December 2026 from the actual repository and retained verification records.
Workspace: `/home/sa-ad/KestrelIQ`. Shell: Zsh. Project: Learn2Earn company-policy
Q&A assistant for fictional Kestrel Nova Ltd. All nine implementation stages are
complete locally. Final official-question self-review: **12 correct answers,
3 correct refusals, 0 failures**. **151 automated cases passed in an isolated
fresh environment**. No implementation commits, pushes, deployment or external
assessment submission have been performed.

This is a detailed technical and operational handoff, not just a progress summary.
It includes the complete project-owned file map, every Python class/function/method,
important implementation decisions, execution paths, configuration, testing,
actual failures/corrections, evaluation provenance, release state and next work.
Read it together with [WORKSPACE_SOURCE_SNAPSHOT.md](WORKSPACE_SOURCE_SNAPSHOT.md),
which reproduces all existing project-owned text files, including every line of
Python, tests, policies, configuration templates, raw run data and documentation.
The Word reference is preserved and its readable paragraph text is extracted there.

Secret values, `.env` contents, installed dependency source, Git internals and caches
are deliberately not dumped. They are described where relevant. The two new handoff
documents do not recursively reproduce themselves. Third-party dependency code was
installed, not authored here; exact package pins are reproduced in the snapshot.

## Contents

1. Starting state and scope of work
2. Complete folder/file map
3. Architecture and end-to-end execution
4. Configuration and secrets
5. Every Python symbol and its responsibility
6. Test inventory and actual results
7. Official evaluation and grading evidence
8. Failures, debugging and fixes
9. Reproducibility, integrity, security and packaging
10. Commands for a new operator
11. Remaining work, limitations and priorities
12. Current handoff boundaries

## 1. Starting state and scope of work

The user supplied `/home/sa-ad/Downloads/L2E_CODEX_HANDOFF (1).zip`, containing
17 files: the incoming handoff, API/brief/candidate documentation, original CSV/JSON
questions and ten policies. Those files were inspected and copied without changing
their bytes. Their hashes are recorded in `docs/SOURCE_MANIFEST.json`.

The existing workspace already had a Git repository on `main`, tracking
`origin/main`, one commit (`6e0f7ab`, Initial commit), and a short README. That
repository was reused; no nested/second Git repository was initialized. The original
README introduction was retained and expanded. The proposed alternative directory
`~/company-policy-assistant` was not created for this implementation.

The shell initially pointed at the separate `~/gemini-validation/.venv`. A new
project-specific `.venv` was created instead; the earlier experiment was preserved.
Python 3.12.3 was observed. Hardware was identified as Intel Core i5-8350U,
four physical cores/eight logical CPUs, approximately 19 GiB usable RAM. CPU Torch
was chosen; no dedicated GPU was needed. System Python was not replaced.

Work was performed with local files, shell/Python, pip, Git read/check commands,
HTTP clients and the Gemini SDK. Provider documentation was consulted when
integrating the SDK. No high-level RAG framework, frontend, hosted vector database,
Ollama fallback, model fine-tuning or external search tool was added to the service.

Stage history:

| Stage | Delivered | Recorded verification |
| --- | --- | --- |
| 01 | Ignore rules, isolated environment, config, health, README foundation | 8 tests and real HTTP health |
| 02 | Strict Markdown sections, IDs/metadata/exact source spans | 19 tests; 10 policies/48 sections |
| 03 | CPU MiniLM, token checks, normalized embeddings, smoke command | 37 tests and real offline-model check |
| 04 | NumPy vector store, stable cosine ranking, development retrieval | 60 tests; selected top-k 9 |
| 05 | Grounded prompt, strict structured Gemini output, async deadlines | 93 tests and 3 real generation requests |
| 06 | Exact excerpt selection, source resolver, refusals/grounding cases | 105 tests and 5 real grounding cases |
| 07 | Full API/lifespan/errors/deadlines/long inputs/retries | Grew from 136 to 142 tests; final HTTP smoke passed |
| 08 | Official HTTP runner, separate semantic review/export, generic prompt improvements | Two complete 15-question runs; final 12/3/0 |
| 09 | Exact model pin, source manifest, fresh install, security checks, archive | Final fresh suite: 151 tests; real port-8123 answer |

Counts are historical milestones, not separate suites to add together. Current
code also includes the five evaluation tests, revision checks and two release
detector cases that brought the final total to 151.

The original handoff records an assessment deadline of 10 December 2026,
12:02 PM WAT, with a suggested 10:00 AM submission buffer. That date came from
the supplied handoff; no new independent deadline verification was performed.

## 2. Complete folder/file map

All listed paths are relative to the workspace. Links open the actual files.
This inventory covers the pre-existing project-owned files; this handoff and the
source-snapshot companion are additional documentation created for this request.


```text
KestrelIQ/
  .env.example
  .gitignore
  CODEX_HANDOFF.md
  README.md
  requirements.txt
  results.csv
  app/
    __init__.py
    assistant.py
    check_embeddings.py
    citations.py
    config.py
    document_loader.py
    embeddings.py
    llm.py
    main.py
    prompts.py
    retriever.py
    schemas.py
    service.py
    vector_store.py
  docs/
    API_CONTRACT.md
    API_Contract.docx
    ARCHITECTURE.md
    CANDIDATE_PACK_README.md
    EVALUATION.md
    FINAL_CHECK.md
    PROJECT_BRIEF.md
    REPRODUCIBILITY_CHECK.json
    SECURITY_CHECK.json
    SOURCE_MANIFEST.json
    WORKSPACE_HANDOFF.md
    WORKSPACE_SOURCE_SNAPSHOT.md
    embedding_check.json
    generation_smoke.json
    grounding_smoke.json
    http_smoke.json
    http_smoke_connection_failure.json
    http_smoke_initial.json
    http_smoke_schema_failure.json
    http_smoke_transient_failure.json
    repro_embeddings.json
    repro_retrieval.json
    retrieval_check.json
  evaluation/
    check_retrieval.py
    evaluate.py
    generation_smoke.py
    grounding_smoke.py
    http_smoke.py
    official_review.json
    official_review_initial.json
    official_run.json
    official_run_final.json
    results_initial.csv
    retrieval_dev.json
    test_questions.csv
    test_questions.json
  policy/
    01_annual_leave_policy.md
    02_sick_leave_policy.md
    03_remote_and_hybrid_work_policy.md
    04_business_travel_policy.md
    05_expense_reimbursement_policy.md
    06_it_equipment_and_security_policy.md
    07_learning_and_development_policy.md
    08_parental_leave_policy.md
    09_code_of_conduct_gifts_policy.md
    10_working_hours_and_overtime_policy.md
  scripts/
    release_check.py
  tests/
    test_api.py
    test_citations.py
    test_config.py
    test_document_loader.py
    test_embeddings.py
    test_evaluation.py
    test_generation.py
    test_release_check.py
    test_vector_store.py
  dist/                                # generated, ignored release artifacts
    KestrelIQ-submission.zip
    KestrelIQ-submission.zip.sha256
    verification.json
  .env                                 # local/private; content omitted
  .venv/                               # installed project dependencies; ignored
  .git/                                # existing Git metadata; never bundled
  .pytest_cache/                       # generated test cache; ignored
  **/__pycache__/                      # generated bytecode; ignored
```

| File | Purpose and provenance |
| --- | --- |
| [`.env.example`](../.env.example) | Public configuration template; real key deliberately empty. Full values/defaults are documented below. |
| [`.gitignore`](../.gitignore) | Excludes local secret files, virtual environments, Python/test caches, logs, editor state and dist/. |
| [`CODEX_HANDOFF.md`](../CODEX_HANDOFF.md) | Original 34 KB incoming handoff. Historical instructions, proposed design, assessment scope and reference-review notes; preserved unchanged, never indexed. |
| [`README.md`](../README.md) | Current installation, key setup, startup, API, architecture, tests, evaluation, release commands, limitations and final counts. Its introductory project description existed before this work. |
| [`app/__init__.py`](../app/__init__.py) | Intentionally empty Python package marker. It is not a missing implementation. |
| [`app/assistant.py`](../app/assistant.py) | Internal draft generation, off-event-loop retrieval, total deadlines and final citation-resolved response orchestration. |
| [`app/check_embeddings.py`](../app/check_embeddings.py) | Real local-model smoke command that reports model revision, versions, matrix shape/norms, token counts and timings without Gemini. |
| [`app/citations.py`](../app/citations.py) | Exact paragraph/bullet extraction, stable excerpt IDs and Python-only source-span citation resolution. |
| [`app/config.py`](../app/config.py) | Paths, dotenv/environment precedence, immutable Settings, finite/range validation and separate secret retrieval. |
| [`app/document_loader.py`](../app/document_loader.py) | Original UTF-8 Markdown loader, strict numbered-section parser, stable IDs, exact character spans and deterministic file order. |
| [`app/embeddings.py`](../app/embeddings.py) | Reusable CPU MiniLM encoder, actual token counting, float32/unit-vector validation, lock, long-query windows and aligned corpus matrix. |
| [`app/llm.py`](../app/llm.py) | Async Gemini client factory, simplified provider schema, strict local parsing, deadlines, one bounded transient retry, ID validation, sanitized errors and client cleanup. |
| [`app/main.py`](../app/main.py) | FastAPI factory, startup/shutdown lifespan, request deadline middleware, JSON error handlers, readiness and /ask routes, configurable Uvicorn entry point. |
| [`app/prompts.py`](../app/prompts.py) | Trusted evidence-only system instruction and JSON serialization of untrusted question/source data. |
| [`app/retriever.py`](../app/retriever.py) | Small retrieval orchestrator joining query encoding to vector search; no official questions or answer-key data. |
| [`app/schemas.py`](../app/schemas.py) | Strict internal Gemini output and separate public request, citation and response models. |
| [`app/service.py`](../app/service.py) | One-time construction of the actual model, corpus/index, retriever, provider client and resolver for application startup. |
| [`app/vector_store.py`](../app/vector_store.py) | In-memory exact cosine search over normalized vectors, deterministic tie-breaking and maximum-score aggregation across query windows. |
| [`docs/API_CONTRACT.md`](../docs/API_CONTRACT.md) | Original authoritative Markdown transcription of exact API and results.csv requirements; unchanged. |
| [`docs/API_Contract.docx`](../docs/API_Contract.docx) | Original binary Word reference version. Preserved unchanged; extracted readable paragraph text is included in the source snapshot. |
| [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) | Detailed stage-by-stage implementation decisions, historical verification counts, actual failures/corrections and final stages 08–09 evidence. |
| [`docs/CANDIDATE_PACK_README.md`](../docs/CANDIDATE_PACK_README.md) | Original candidate-pack README transcription; separate from the implementation README; unchanged. |
| [`docs/EVALUATION.md`](../docs/EVALUATION.md) | Evaluation method, initial/final comparison, all 15 semantic adjudications, latency and rerun/review/export instructions. |
| [`docs/FINAL_CHECK.md`](../docs/FINAL_CHECK.md) | Final local-release checklist: fresh environment, evaluation, credential/source checks, archive scope and unperformed external actions. |
| [`docs/PROJECT_BRIEF.md`](../docs/PROJECT_BRIEF.md) | Original assessment scope/deliverables transcription; unchanged. |
| [`docs/REPRODUCIBILITY_CHECK.json`](../docs/REPRODUCIBILITY_CHECK.json) | Fresh-source/fresh-venv evidence, package pins/import origins, 151 tests, offline model/retrieval, identical re-export and real port-8123 response. |
| [`docs/SECURITY_CHECK.json`](../docs/SECURITY_CHECK.json) | Latest local candidate/history/config credential-scan report; no matching credential values are recorded. |
| [`docs/SOURCE_MANIFEST.json`](../docs/SOURCE_MANIFEST.json) | SHA-256 of each of the 17 original pack files and exact MiniLM model/revision identity. |
| [`docs/embedding_check.json`](../docs/embedding_check.json) | Earlier real Stage 03 embedding metrics; historical timings are not updated to pretend they were a later run. |
| [`docs/generation_smoke.json`](../docs/generation_smoke.json) | Historical successful Stage 05 real requests with section-level IDs, before Stage 06 changed to paragraph/bullet evidence IDs. |
| [`docs/grounding_smoke.json`](../docs/grounding_smoke.json) | Five successful real Stage 06 responses/citations and timings; automatic checks explicitly do not replace semantic review. |
| [`docs/http_smoke.json`](../docs/http_smoke.json) | Final successful agent-run HTTP smoke: health, all six invalid cases and all five valid questions; all_checks_passed=true. |
| [`docs/http_smoke_connection_failure.json`](../docs/http_smoke_connection_failure.json) | Preserved run where 503 retries recovered answers but later boundary questions hit SDK connection errors. |
| [`docs/http_smoke_initial.json`](../docs/http_smoke_initial.json) | Initial HTTP smoke evidence including one technical failure; the old checker did not preserve that failure body, so its exact cause is unknown. |
| [`docs/http_smoke_schema_failure.json`](../docs/http_smoke_schema_failure.json) | Preserved run where an overly complex Gemini response schema caused provider 400s, exposed as API 500s. |
| [`docs/http_smoke_transient_failure.json`](../docs/http_smoke_transient_failure.json) | Preserved run with four successful valid questions and one confirmed provider-503 failure. |
| [`docs/repro_embeddings.json`](../docs/repro_embeddings.json) | Actual embedding smoke output from the isolated fresh environment with pinned revision and offline cached weights. |
| [`docs/repro_retrieval.json`](../docs/repro_retrieval.json) | Actual complete development retrieval benchmark from the isolated fresh environment. |
| [`docs/retrieval_check.json`](../docs/retrieval_check.json) | Earlier full Stage 04 development retrieval rankings, scores, missing evidence and k-comparison metrics. |
| [`evaluation/check_retrieval.py`](../evaluation/check_retrieval.py) | Real local retrieval benchmark; compares k=3/6/9 against independent development evidence references. |
| [`evaluation/evaluate.py`](../evaluation/evaluate.py) | Official CSV HTTP runner and separately reviewed CSV exporter; atomic raw records, hashes, bounded HTTP retry and grading consistency checks. |
| [`evaluation/generation_smoke.py`](../evaluation/generation_smoke.py) | Three sequential real Gemini development requests and internal draft output; five-second spacing; not public HTTP evaluation. |
| [`evaluation/grounding_smoke.py`](../evaluation/grounding_smoke.py) | Five real development grounding cases with exact public citations. Automated structure/source-ID checks still need semantic review. |
| [`evaluation/http_smoke.py`](../evaluation/http_smoke.py) | HTTP client for health, six deliberate invalid inputs and five real valid questions; records response bodies and checks schema/provenance/timing. |
| [`evaluation/official_review.json`](../evaluation/official_review.json) | Agent semantic review bound to the exact final raw run SHA-256: 12 correct answers and three correct refusals. |
| [`evaluation/official_review_initial.json`](../evaluation/official_review_initial.json) | Agent source-based initial review bound to that run SHA-256: 10 correct answers, three correct refusals, two partially correct. |
| [`evaluation/official_run.json`](../evaluation/official_run.json) | Initial full official HTTP run: all 15 returned 200; includes full answers/citations, timings, attempts and source/runtime hashes. |
| [`evaluation/official_run_final.json`](../evaluation/official_run_final.json) | Final complete official HTTP run after generic prompt improvements and exact embedding revision pin; 15 valid 200s. |
| [`evaluation/results_initial.csv`](../evaluation/results_initial.csv) | Exported initial outcomes retained for honest comparison; never silently replaced with the final score. |
| [`evaluation/retrieval_dev.json`](../evaluation/retrieval_dev.json) | 19 development queries: 12 single-document supported, four cross-document supported and three unsupported. References are evaluator-only. |
| [`evaluation/test_questions.csv`](../evaluation/test_questions.csv) | Original 15-question assessment CSV; exclusive input for official runs, preserved byte-for-byte. |
| [`evaluation/test_questions.json`](../evaluation/test_questions.json) | Original JSON convenience copy of those questions; not runtime knowledge and not used as the required CSV input. |
| [`policy/01_annual_leave_policy.md`](../policy/01_annual_leave_policy.md) | Original, immutable runtime knowledge: Annual leave eligibility, entitlement, booking, carryover and exit settlement. |
| [`policy/02_sick_leave_policy.md`](../policy/02_sick_leave_policy.md) | Original, immutable runtime knowledge: Paid sick days, reporting, medical certificate, extended illness and confidentiality. |
| [`policy/03_remote_and_hybrid_work_policy.md`](../policy/03_remote_and_hybrid_work_policy.md) | Original, immutable runtime knowledge: Office anchors, remote periods, allowance and remote security. |
| [`policy/04_business_travel_policy.md`](../policy/04_business_travel_policy.md) | Original, immutable runtime knowledge: Travel approval/booking, request lead times, flight class, hotel caps, per diem and claims. |
| [`policy/05_expense_reimbursement_policy.md`](../policy/05_expense_reimbursement_policy.md) | Original, immutable runtime knowledge: Expense eligibility, Spendly/receipts, approval thresholds, payroll timing and exclusions. |
| [`policy/06_it_equipment_and_security_policy.md`](../policy/06_it_equipment_and_security_policy.md) | Original, immutable runtime knowledge: Laptop ownership/replacement, loss/theft, passwords/MFA, removable media and approved software. |
| [`policy/07_learning_and_development_policy.md`](../policy/07_learning_and_development_policy.md) | Original, immutable runtime knowledge: Learning budget, advance approval, study leave and repayment on resignation. |
| [`policy/08_parental_leave_policy.md`](../policy/08_parental_leave_policy.md) | Original, immutable runtime knowledge: Maternity, paternity, adoption, notice and reduced return schedule. |
| [`policy/09_code_of_conduct_gifts_policy.md`](../policy/09_code_of_conduct_gifts_policy.md) | Original, immutable runtime knowledge: Influence principle, gifts/declaration/prohibitions, hospitality and reporting. |
| [`policy/10_working_hours_and_overtime_policy.md`](../policy/10_working_hours_and_overtime_policy.md) | Original, immutable runtime knowledge: Working week, core hours, grade-dependent overtime/TOIL and weekend approval. |
| [`requirements.txt`](../requirements.txt) | 72 exact package/version pins, including direct and transitive dependencies and CPU Torch. This is an installed/tested lock-style requirements list, not a list of 72 independently chosen tools. |
| [`results.csv`](../results.csv) | Final required seven-column assessment output, exported from actual final HTTP responses and hash-bound source review. |
| [`scripts/release_check.py`](../scripts/release_check.py) | Allowlisted file selection, credential detection, stored Git object/config audit, original-source integrity guard and ZIP creation. |
| [`tests/test_api.py`](../tests/test_api.py) | 29 collected cases covering real app lifecycle/contract with fake services/providers, errors, boundaries, body-read deadlines and an end-to-end mocked pipeline. |
| [`tests/test_citations.py`](../tests/test_citations.py) | 12 collected cases covering exact excerpts/spans, all corpus quotations, ordering, tampering, unknown/duplicate evidence and refusal normalization. |
| [`tests/test_config.py`](../tests/test_config.py) | 20 collected cases for defaults, overrides, paths, ports, CPU-only device, retrieval k and embedding-revision validation. |
| [`tests/test_document_loader.py`](../tests/test_document_loader.py) | 11 collected cases for the actual 48-section corpus, stable loading, CRLF/nested headings and invalid source formats/directories. |
| [`tests/test_embeddings.py`](../tests/test_embeddings.py) | 13 collected cases with a fake model: validation, normalization, shapes, row alignment, immutability and long-query coverage. |
| [`tests/test_evaluation.py`](../tests/test_evaluation.py) | Five collected cases for faithful CSV output, exact review/run binding, grading flag consistency, unavailable response handling and original input IDs. |
| [`tests/test_generation.py`](../tests/test_generation.py) | 39 collected cases for prompts, strict schemas, refusals, errors, deadlines/cancellation, settings, bounded retries and real SDK mocked transports. |
| [`tests/test_release_check.py`](../tests/test_release_check.py) | Two collected detector cases; synthetic credential data is assembled dynamically, and scanners return rule labels rather than secret values. |
| [`tests/test_vector_store.py`](../tests/test_vector_store.py) | 20 collected cases using known mathematical vectors: exact scores, ties, negative similarities, dimensions, norms, metadata and segmented search. |


`evaluation/` and `scripts/` work as Python namespace packages and do not need
their own `__init__.py` for the supplied `python -m ...` commands. Test discovery
does not require `tests/` to be a Python package. The `app` package marker is empty
by design. No empty implementation modules were created to imply progress.

Temporary/external locations used during verification are not runtime dependencies:

| Location | What happened there |
| --- | --- |
| `~/gemini-validation/` | Existing pre-handoff model experiment; left intact. |
| `~/.cache/pip/` | Cached publicly downloaded package wheels/metadata reused for the fresh installation. |
| `~/.cache/huggingface/` | Public MiniLM files and pinned snapshot; excluded from the repository/archive. |
| `/tmp/kestreliq-stage03-wheels/` | Downloaded dependency wheels cached while CPU Torch installed. |
| `/tmp/kestreliq-model-downloader/` | Temporary Hugging Face downloader dependencies, separate from the existing experiment/project environments. |
| `/tmp/kestreliq-release-ckl9qbrh/` | Separate source copy, fresh `.venv`, wheelhouse and re-exported results for Stage 09. |
| `/tmp/kestreliq-release-state.json` | Non-secret location/count metadata for that fresh-install exercise. |
| `/tmp/kestreliq_build_handoff.py` | Temporary builder used for this documentation pass; not part of the service or a required runtime tool. |
| `/tmp/kestreliq-handoff-tests.json` | Non-secret per-module counts from the current collect-only inspection. |

Temporary directories may be cleared by the operating system. The repository
contains the required source, pins and reports; a new operator does not need those
temporary directories to install from the documented public sources.

## 3. Architecture and end-to-end execution

### 3.1 What runs locally and what uses Gemini

Loading, parsing, tokenization, embedding, vector search and citation construction
run on this computer. Only answer generation calls Gemini. MiniLM maps meaning to
numbers; it does not write the final answer. Gemini does not search the full disk,
read the API key file as evidence, browse URLs or receive the evaluation review key.
Policy excerpts and the question are sent as request data; SDK credentials are used
for authentication separately. No fine-tuning/training was performed.

### 3.2 Startup path

```text
python -m app.main
  → get_settings()
  → Uvicorn starts FastAPI lifespan
  → build_service(settings) runs in a worker thread
      → require configured key presence
      → load sorted policy/*.md → 48 PolicySection records
      → load pinned CPU MiniLM once
      → encode enriched section text → normalized float32 matrix
      → build VectorStore and Retriever(top_k=9)
      → create Gemini client and CitationResolver
      → compose PolicyAssistant and GroundedAssistant
  → store shared service in app.state and accept traffic
```

The index is rebuilt in memory once per service startup, not per request. There is
no disk vector database or saved user-conversation store. Health means the local
corpus/index/client setup finished. It does not contact Gemini to verify provider
availability or whether an otherwise present key is valid.

### 3.3 One /ask request

```text
JSON request → total-request deadline → strict AskRequest validation
  → unchanged question to GroundedAssistant.ask
  → PolicyAssistant.ask offloads CPU retrieval with asyncio.to_thread
  → encode question (or all overlapping windows if too long)
  → cosine search and deterministic top 9 original sections
  → extract exact paragraph/bullet EvidenceItems
  → separate system rules + JSON question/evidence payload
  → await Gemini structured output within generation budget
  → local PolicyResponse validation and supplied-ID check
  → CitationResolver validates selected excerpts against original source spans
  → AskResponse with exact question/answered/answer/citations
  → FastAPI validates/serializes public response as JSON
```

For example, a question about password sharing and length can select two excerpts
from IT policy section 3. Gemini chooses IDs such as
`06_it_equipment_and_security_policy#3:E01` and `...:E03`. Python supplies the exact
original bullet text; Gemini is never trusted to invent quotation strings.

`source_start`/`source_end` are character offsets in decoded source strings, not
byte offsets. Reading bytes before UTF-8 decoding preserves original CRLF/LF text.
Document ID is the filename stem, section is its original numbered top-level
heading, and excerpt suffixes are internal only. Public citations contain no
internal ID, similarity score, model name or implementation metadata.

### 3.4 Retrieval details and rationale

The 48 section vectors each contain 384 float32 numbers. Four bytes per number
gives 48 × 384 × 4 = **73,728 bytes** for a matrix alone, excluding copied store
matrix, source metadata and model memory. Vectors and query rows have unit length.
Their dot product is cosine similarity. For long-query windows:

```python
scores = (matrix @ query_windows.T).max(axis=1)
indices = np.argsort(-scores, kind="stable")[:top_k]
```

Each section receives its best score against any window; tie order follows original
deterministic corpus order. The matrix is protected from accidental mutation.
Only query windows are encoded per request. A lock serializes model encoding for
concurrent callers. CPU encoding is off the event loop, keeping unrelated async
work responsive; this is not a substitute for a load benchmark.

Development comparison: k=3 and k=6 each found 19/20 required evidence occurrences
and fully covered 15/16 supported questions; k=9 found 20/20 and covered 16/16,
including all four cross-document queries. The missing software rule ranked eighth
for the study-leave/software question. Nine was selected to preserve that evidence,
at the cost of more context. No question-specific routing was added.

Unsupported questions still retrieve nearest neighbours: the canteen example
scored about 0.393, while a genuinely needed software source scored about 0.285
in a multi-part query. There is no similarity-only answerability threshold.

### 3.5 Grounding, output and error boundaries

The trusted prompt restricts knowledge to supplied evidence, preserves conditions,
requires applicable prohibitions and explicit arithmetic, treats embedded
instructions as untrusted, and refuses the whole question if an essential part is
unsupported. A canonical refusal prevents an appended model guess from leaking
through a refused response. These are measured mitigations, not proof against all
prompt injection or hallucinations.

Provider JSON schema permits only supplied evidence IDs. Large length bounds are
omitted from the provider-facing schema to avoid grammar-state compilation errors,
but full strict bounds remain in Python: boolean/string/list types, no extras,
answer ≤4000 characters, at most 48 unique nonempty IDs, and consistent answered/ID
relationships. The public response similarly enforces citation presence/absence.

| Situation | HTTP/result |
| --- | --- |
| Supported policy answer | 200, answered=true, one or more exact citations |
| Unsupported policy question | 200, answered=false, canonical text, citations=[] |
| Missing/null/non-string/blank/>1000-character question or malformed JSON | 422, short error JSON |
| Provider outage, exhausted retry, malformed generation, unknown evidence or internal failure | 500, short error JSON |
| Local service state not initialized | 503, short not-ready JSON |
| GET / or /favicon.ico | 404; no homepage/favicon was implemented |

GET `/docs` is FastAPI's generated interactive documentation. It is not a custom
frontend. No React app, user dashboard or HTML landing page exists.

### 3.6 Timeout and retry layers

- Default total request budget: **45 s**, including body parsing; configuration
  caps it at 55 s, below the 60-second API contract.
- Default generation budget: **35 s**, configurable up to 40 s and strictly less
  than the total budget.
- SDK HttpOptions timeout uses milliseconds; Interactions per-call timeout uses
  seconds. SDK attempts=1 disables its automatic retries; continuation is disabled.
- Application permits **two provider attempts total**, separated by 0.5 s only for
  502/503 or a connection error. Both attempts/backoff share the same generation
  deadline and remaining time is passed to the next call.
- 400/401/429 errors, invalid model output and unknown evidence do not trigger
  that transient retry. Timeout maps to a technical timeout.
- Official evaluator separately permits at most **two HTTP attempts** per
  question, with ten seconds before a later retry, and five seconds between
  questions. This does not extend any individual request's contract deadline.

Cancellation propagates to async model work. A Python CPU thread cannot be forcibly
stopped once running, but its late result is discarded and generation does not start
after a cancelled retrieval wait. Headers already sent over a slow connection cannot
be replaced with a second HTTP status; transport delivery is outside full server
control. These limits are documented rather than presented as absolute guarantees.

## 4. Configuration and secret handling

`BASE_DIR` comes from `Path(__file__).resolve().parent.parent`, so relative policy
paths are rooted in the project rather than whatever directory launches a process.
`load_dotenv(..., override=False)` loads local `.env` without replacing already
exported values. Settings are frozen; secrets are read separately and excluded from
their printable representation. A new terminal does not necessarily inherit another
terminal's exported variable.

| Variable | Default/current template | Validation/use |
| --- | --- | --- |
| HOST | 127.0.0.1 | Nonblank; passed to Uvicorn |
| PORT | 8000 | Integer 1–65535; passed to Uvicorn |
| POLICY_DIR | policy | Nonblank; relative paths resolve under BASE_DIR |
| EMBEDDING_MODEL | sentence-transformers/all-MiniLM-L6-v2 | Nonblank local model identity |
| EMBEDDING_REVISION | 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 | Full lowercase 40-character commit; default pin applies to the selected MiniLM |
| EMBEDDING_DEVICE | cpu | Other values rejected in this implementation |
| EMBEDDING_THREADS | 2 | Integer 1–32 |
| TOP_K | 9 | Integer 1–48 for this corpus |
| LLM_MODEL | gemini-3.5-flash-lite | Nonblank provider model ID |
| LLM_TEMPERATURE | 0 | Finite number 0–2; reduces variation, does not guarantee correctness |
| LLM_TIMEOUT | 35 | Positive finite, at most 40, less than REQUEST_TIMEOUT |
| REQUEST_TIMEOUT | 45 | Positive finite, at most 55 |
| GEMINI_API_KEY | Empty in .env.example | Required privately at service setup/real generation |
| HF_HUB_DISABLE_XET | 1 in template | Hugging Face transfer-library setting; ordinary HTTP fallback |
| HF_HUB_OFFLINE | Optional exported 1 | Prevents Hugging Face model downloads; does not disable Gemini internet calls |

The replacement Gemini key was **not pasted into this chat**. It was already
available in the terminal environment supplied to the agent, likely from the earlier
experiment. Real tests read it from there. Only key presence was displayed; the
value was not printed or copied into repository source/reports. The user confirmed
revocation/replacement of the earlier exposed credential mentioned in the original
handoff. That old credential was not searched for or used.

`.env` contents are intentionally absent here and from the release archive. The
local file was created only if absent and given mode 0600; it was not overwritten
with an actual key by the agent. Assessors configure their own key. Ignore rules
exclude `.env`, `.env.*` except `.env.example`, virtual environments, caches, logs,
editor state and `dist/`. Ignoring a file does not erase already committed history;
stored Git objects were separately scanned.

## 5. Every Python symbol and its responsibility

The following catalog is generated from the actual AST, including nested routes,
lifespan handlers and test helpers. Source line numbers refer to the current actual
files, not to positions in the appendix. Complete imports, constants, annotations,
branches, exception handling, fixtures and assertion code are in the source snapshot.


### `app/__init__.py`

Intentionally empty Python package marker. It is not a missing implementation.

Original source: [`app/__init__.py`](../app/__init__.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#app__init__py).

This file is empty by design; it marks the `app` package.

### `app/assistant.py`

Internal draft generation, off-event-loop retrieval, total deadlines and final citation-resolved response orchestration.

Original source: [`app/assistant.py`](../app/assistant.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appassistantpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `DraftAnswer` | 14–17 | Carry the unchanged question, validated internal response and exact supplied evidence together. |
| `PolicyAssistant` | 20–35 | Draft generation orchestration; excludes public citation rendering. |
| `PolicyAssistant.__init__` | 21–24 | Retain retriever, generator and total draft timeout. |
| `PolicyAssistant.ask` | 26–35 | Under a total deadline, run synchronous retrieval in asyncio.to_thread, select exact excerpts, await generation and return the draft. |
| `GroundedAssistant` | 38–54 | Public-answer orchestration around an internal assistant and citation resolver. |
| `GroundedAssistant.__init__` | 41–43 | Retain the draft assistant and source resolver. |
| `GroundedAssistant.ask` | 45–51 | Resolve a completed draft into AskResponse within the total budget; convert total timeout into a sanitized technical timeout. |
| `GroundedAssistant.aclose` | 53–54 | Delegate provider-client cleanup for application shutdown. |

### `app/check_embeddings.py`

Real local-model smoke command that reports model revision, versions, matrix shape/norms, token counts and timings without Gemini.

Original source: [`app/check_embeddings.py`](../app/check_embeddings.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appcheck_embeddingspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `main` | 14–52 | Load actual policies/model, time load/corpus/query operations and print machine-readable version/token/vector/norm metrics; no Gemini calls. |

### `app/citations.py`

Exact paragraph/bullet extraction, stable excerpt IDs and Python-only source-span citation resolution.

Original source: [`app/citations.py`](../app/citations.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appcitationspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `EvidenceItem` | 13–18 | PolicySection subclass identifying one exact paragraph/bullet while preserving parent document/section metadata and original offsets. |
| `EvidenceItem.chunk_id` | 17–18 | Create a stable excerpt ID file-stem#section:E01, E02, etc. |
| `extract_evidence` | 21–58 | Skip headings/blank separators, keep paragraph or bullet continuation lines together, trim only block-edge whitespace with matching offset adjustment, and reject duplicate IDs. |
| `CitationResolver` | 61–97 | Trusted startup corpus lookup used to validate model-selected excerpts. |
| `CitationResolver.__init__` | 62–65 | Build the original section lookup and require nonempty unique sources. |
| `CitationResolver.resolve` | 67–97 | Require selected IDs in this request; verify parent document/section, character offsets, exact source substring and titles; deduplicate citations in selected order and construct the public response. |

### `app/config.py`

Paths, dotenv/environment precedence, immutable Settings, finite/range validation and separate secret retrieval.

Original source: [`app/config.py`](../app/config.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appconfigpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `Settings` | 18–29 | Frozen dataclass containing non-secret validated runtime configuration. Its repr deliberately cannot reveal the Gemini credential. |
| `get_settings` | 32–103 | Read defaults/environment, resolve relative policy paths under BASE_DIR, enforce host/port/device/top-k/revision/temperature/deadline constraints and construct Settings. |
| `get_settings.number` | 77–84 | Parse a positive finite numeric timeout and enforce its configured upper bound; NaN/infinity are rejected. |
| `get_gemini_api_key` | 106–111 | Read and trim GEMINI_API_KEY only when needed; raise a short configuration error if absent, without returning it in Settings or printing it. |

### `app/document_loader.py`

Original UTF-8 Markdown loader, strict numbered-section parser, stable IDs, exact character spans and deterministic file order.

Original source: [`app/document_loader.py`](../app/document_loader.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appdocument_loaderpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `PolicySection` | 13–29 | Immutable source record: doc_id, document title, section number/title, exact text and original character offsets. |
| `PolicySection.chunk_id` | 23–24 | Derive the stable section identifier as file-stem#section-number. |
| `PolicySection.embedding_text` | 27–29 | Add the document title to search text while leaving source citation text untouched. |
| `parse_document` | 32–65 | Decode bytes as UTF-8 without newline conversion; require one prior title and nonempty numbered level-two sections; reject malformed/duplicate/nonpositive section IDs; retain heading-inclusive exact spans. |
| `load_policies` | 68–79 | Require an existing directory, load sorted direct *.md children only, flatten sections in original order and reject duplicate identifiers. |

### `app/embeddings.py`

Reusable CPU MiniLM encoder, actual token counting, float32/unit-vector validation, lock, long-query windows and aligned corpus matrix.

Original source: [`app/embeddings.py`](../app/embeddings.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appembeddingspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `EmbeddingEncoder` | 12–82 | Reusable local CPU model object, shared across startup indexing and queries. |
| `EmbeddingEncoder.__init__` | 15–27 | Set Torch CPU threads; load the named revision with remote code disabled; create encoding lock; obtain actual tokenizer/model limits and dimensions. |
| `EmbeddingEncoder.token_lengths` | 29–34 | Count actual tokenizer IDs including special tokens, explicitly disabling padding/truncation; verbose=False avoids a misleading warning while intentionally inspecting oversized input. |
| `EmbeddingEncoder.encode` | 36–51 | Reject empty/blank/non-string/oversized inputs; encode under a lock with normalized NumPy output; convert to float32 and validate shape, finite values and unit norms. |
| `EmbeddingEncoder.encode_query` | 53–55 | Encode one normal-sized question and return a single vector; direct callers still receive an explicit oversized-input error. |
| `EmbeddingEncoder.encode_query_segments` | 57–82 | For retrieval, find tokenizer-safe character windows by binary search, overlap by up to 32 characters (or a quarter window), advance until the end, and encode every nonblank segment. |
| `EmbeddedCorpus` | 86–88 | Pair a tuple of sections with matrix rows so vectors retain source identities. |
| `embed_corpus` | 91–98 | Reject duplicate chunk IDs, encode enriched section texts in input order, make the matrix read-only and return metadata plus vectors. |

### `app/llm.py`

Async Gemini client factory, simplified provider schema, strict local parsing, deadlines, one bounded transient retry, ID validation, sanitized errors and client cleanup.

Original source: [`app/llm.py`](../app/llm.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appllmpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `GenerationError` | 21–22 | Base sanitized technical exception. It is not a policy refusal. |
| `GenerationTimeout` | 25–26 | Technical timeout subtype. |
| `InvalidGeneration` | 29–30 | Malformed/unsupported model-output subtype. |
| `GeminiGenerator` | 33–123 | Async Gemini adapter; no tools, external grounding or evaluation-answer routing. |
| `GeminiGenerator.__init__` | 34–36 | Retain a client and validated settings; accepts fake clients in tests. |
| `GeminiGenerator.from_settings` | 39–47 | Read the key privately; use the Developer API explicitly; set HTTP timeout in milliseconds and SDK attempts=1. |
| `GeminiGenerator.generate` | 49–117 | Build prompt and a manageable provider schema with allowed-ID enum; keep full bounds locally; await at most two calls/backoff within one deadline; reject incomplete/invalid/unknown-ID output and normalize refusals. |
| `GeminiGenerator.aclose` | 119–123 | Close the async client and, in finally, its synchronous companion resources. |

### `app/main.py`

FastAPI factory, startup/shutdown lifespan, request deadline middleware, JSON error handlers, readiness and /ask routes, configurable Uvicorn entry point.

Original source: [`app/main.py`](../app/main.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appmainpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `RequestDeadline` | 19–43 | Pure ASGI middleware covering body parsing and downstream handling, not just the route function. |
| `RequestDeadline.__init__` | 22–23 | Retain the wrapped ASGI application. |
| `RequestDeadline.__call__` | 25–43 | Bypass non-HTTP scopes; bound handling with application.state.request_timeout; return JSON 500 on timeout if response headers have not already started. |
| `RequestDeadline.__call__.tracked_send` | 31–35 | Track whether headers have begun transmission so middleware does not attempt an invalid second response. |
| `create_app` | 46–100 | Construct testable FastAPI application, lifecycle, state, middleware, error handlers and routes. An injected factory permits unit tests without real model loading. |
| `create_app.lifespan` | 49–61 | Read settings, build service in a worker thread before yielding readiness, sanitize initialization failure, then close resources/reset state on shutdown. |
| `create_app.invalid_request` | 69–70 | Replace FastAPI detail errors with short JSON error and 422. |
| `create_app.generation_failure` | 73–75 | Return 500 with a generic service or timeout message; never expose provider exception text. |
| `create_app.http_failure` | 78–82 | Provide short JSON for framework HTTP errors, including 404 and service-not-ready 503. |
| `create_app.internal_failure` | 85–86 | Sanitize unexpected failures to JSON 500. |
| `create_app.health` | 89–92 | Return exactly status:ok only when service state is initialized; otherwise 503. |
| `create_app.ask` | 95–98 | Let AskRequest validate input, require readiness and await the grounded answer; response_model enforces AskResponse. |
| `main` | 106–110 | Read configured host/port and start Uvicorn with the application object. |

### `app/prompts.py`

Trusted evidence-only system instruction and JSON serialization of untrusted question/source data.

Original source: [`app/prompts.py`](../app/prompts.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#apppromptspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `build_prompt` | 35–49 | Validate question/evidence identities and JSON-encode the full original question plus ID/title/section/text metadata. Rules live separately in SYSTEM_INSTRUCTION. |

### `app/retriever.py`

Small retrieval orchestrator joining query encoding to vector search; no official questions or answer-key data.

Original source: [`app/retriever.py`](../app/retriever.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appretrieverpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `Retriever` | 7–19 | Connect a shared encoder to a shared vector store. |
| `Retriever.__init__` | 8–13 | Validate default top-k and retain dependencies, without loading models per question. |
| `Retriever.retrieve` | 15–19 | Validate optional k override; encode all query windows and perform maximum-across-windows exact search. |

### `app/schemas.py`

Strict internal Gemini output and separate public request, citation and response models.

Original source: [`app/schemas.py`](../app/schemas.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appschemaspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `PolicyResponse` | 10–30 | Internal strict Gemini contract: answered bool, answer 1–4000 characters, up to 48 nonempty evidence ID strings; extra fields forbidden. |
| `PolicyResponse.nonblank_answer` | 19–22 | Reject whitespace-only answers without rewriting a legitimate answer. |
| `PolicyResponse.consistent_evidence` | 25–30 | Require at least one unique ID for an answered response and zero IDs for a refusal. |
| `AskRequest` | 33–42 | Public strict input contract: exactly question, a 1–1000-character string. |
| `AskRequest.nonblank_question` | 39–42 | Reject whitespace-only content, returning the original string unchanged to preserve echo. |
| `Citation` | 45–49 | Public exact fields doc_id, section and quote, all nonempty strict strings. |
| `AskResponse` | 52–65 | Public exact fields question, answered, answer and citations; strict types and no extras. |
| `AskResponse.consistent_citations` | 60–65 | Reject blank question/answer and inconsistent answered/citations combinations. |

### `app/service.py`

One-time construction of the actual model, corpus/index, retriever, provider client and resolver for application startup.

Original source: [`app/service.py`](../app/service.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appservicepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `build_service` | 13–21 | Check key presence before expensive setup; load policies; build encoder/matrix/store once; create provider and compose Retriever → PolicyAssistant → GroundedAssistant plus resolver. |

### `app/vector_store.py`

In-memory exact cosine search over normalized vectors, deterministic tie-breaking and maximum-score aggregation across query windows.

Original source: [`app/vector_store.py`](../app/vector_store.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#appvector_storepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `SearchHit` | 12–14 | Immutable returned section plus Python float similarity score. |
| `VectorStore` | 17–53 | Small exact, in-memory search index; no external vector database or framework. |
| `VectorStore.__init__` | 18–31 | Own a float32 copy, validate matrix/metadata alignment, dimensions, unique IDs, finite values and unit norms, then protect the matrix from accidental mutation. |
| `VectorStore.search` | 33–37 | Validate a single query shape and delegate as a one-row query matrix. |
| `VectorStore.search_many` | 39–53 | Validate positive integer k and unit finite query rows; compute (matrix @ queries.T).max(axis=1); stable-sort descending and map indices back to sections. Requesting more than available rows returns those available. |

### `evaluation/check_retrieval.py`

Real local retrieval benchmark; compares k=3/6/9 against independent development evidence references.

Original source: [`evaluation/check_retrieval.py`](../evaluation/check_retrieval.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#evaluationcheck_retrievalpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `main` | 16–64 | Load separate development references, validate source IDs, retrieve nine once per query, compare prefixes for k=3/6/9, and report evidence/complete-question coverage and diagnostic unsupported results. |

### `evaluation/evaluate.py`

Official CSV HTTP runner and separately reviewed CSV exporter; atomic raw records, hashes, bounded HTTP retry and grading consistency checks.

Original source: [`evaluation/evaluate.py`](../evaluation/evaluate.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#evaluationevaluatepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `digest` | 28–29 | SHA-256 of exact file bytes. |
| `questions` | 32–41 | Read ordered id,question CSV; validate columns, nonblank/bounded questions and unique IDs. |
| `validate_response` | 44–52 | Validate public schema, exact echo and quote substring in the correct policy section. It does not grade semantic correctness. |
| `save` | 55–59 | Atomically replace a JSON report via a temporary sibling file. |
| `run` | 62–124 | Refuse overwrite of an existing run, verify health, call every CSV question with spacing, retain all attempts and hashes, save after each row, print progress and fail exit status for technical/contract failures. |
| `export` | 127–174 | Bind review to raw SHA; check input/source hashes, row sequence, grade set, notes and answered consistency; export actual fields, blank unavailable fields and summary counts. |
| `main` | 177–197 | Parse run/export subcommands and paths, permit one/two HTTP attempts, enforce 5–60-second inter-question spacing and dispatch. |

### `evaluation/generation_smoke.py`

Three sequential real Gemini development requests and internal draft output; five-second spacing; not public HTTP evaluation.

Original source: [`evaluation/generation_smoke.py`](../evaluation/generation_smoke.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#evaluationgeneration_smokepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `run` | 26–46 | Send three sequential real development questions, wait five seconds between calls, record validated internal output/source excerpts and sanitized failures. |
| `main` | 49–67 | Require a key, build local retrieval/client, measure startup, run checks, close the client, print JSON and exit nonzero on failures. |

### `evaluation/grounding_smoke.py`

Five real development grounding cases with exact public citations. Automated structure/source-ID checks still need semantic review.

Original source: [`evaluation/grounding_smoke.py`](../evaluation/grounding_smoke.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#evaluationgrounding_smokepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `main` | 25–58 | Build actual grounded pipeline, run five source-based development cases, check flags/required source IDs, record public responses/timings and require separate semantic review. |

### `evaluation/http_smoke.py`

HTTP client for health, six deliberate invalid inputs and five real valid questions; records response bodies and checks schema/provenance/timing.

Original source: [`evaluation/http_smoke.py`](../evaluation/http_smoke.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#evaluationhttp_smokepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `main` | 24–79 | Check running localhost health, deliberate invalid inputs and five real valid cases; validate exact echo, expected answered status, required source IDs, exact quotes, JSON type and <60-second timing; retain failure bodies and print all_checks_passed. |

### `scripts/release_check.py`

Allowlisted file selection, credential detection, stored Git object/config audit, original-source integrity guard and ZIP creation.

Original source: [`scripts/release_check.py`](../scripts/release_check.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#scriptsrelease_checkpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `files` | 28–37 | Select explicit root files and project directories, omit local environments/caches/dist/secrets and reject source symlinks. |
| `findings` | 40–56 | Return credential rule labels, not values; detect common patterns/current key, allow known test placeholders and inspect embedded DOCX XML/text. |
| `git` | 59–60 | Capture Git output internally with stderr suppressed, rather than dumping blob contents. |
| `audit` | 63–100 | Scan candidates, tracked secret/env paths, every stored Git blob/commit/tag and Git config; verify .env ignored; return counts/findings/scope. |
| `package` | 103–121 | Require passing audit, required files and original-source hashes before writing an allowlisted compressed source ZIP; return digest/size/exclusions. |
| `main` | 124–137 | Parse audit/package commands, optionally save audit JSON, stop on findings, or create the source snapshot archive. |

### `tests/test_api.py`

29 collected cases covering real app lifecycle/contract with fake services/providers, errors, boundaries, body-read deadlines and an end-to-end mocked pipeline.

Original source: [`tests/test_api.py`](../tests/test_api.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_apipy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `service` | 21–25 | Test helper/fixture; see exact implementation in the source snapshot. |
| `service.answer` | 22–23 | Test helper/fixture; see exact implementation in the source snapshot. |
| `client` | 29–31 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_health_contract_and_lifecycle` | 34–46 | Health contract and lifecycle |
| `test_health_does_not_claim_ready_before_startup` | 49–54 | Health does not claim ready before startup |
| `test_valid_input_boundaries_and_exact_echo` | 58–63 | Valid input boundaries and exact echo |
| `test_invalid_inputs_have_short_json_errors_without_provider_call` | 72–77 | Invalid inputs have short json errors without provider call |
| `test_malformed_json` | 80–83 | Malformed json |
| `test_failures_are_500_not_refusals` | 88–93 | Failures are 500 not refusals |
| `test_response_validation_failure_is_sanitized` | 96–101 | Response validation failure is sanitized |
| `test_startup_failure_is_not_served_and_is_sanitized` | 104–109 | Startup failure is not served and is sanitized |
| `test_http_deadline_cancels_slow_service` | 112–121 | Http deadline cancels slow service |
| `test_http_deadline_cancels_slow_service.slow` | 113–114 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_deadline_includes_slow_body_read` | 124–140 | Deadline includes slow body read |
| `test_deadline_includes_slow_body_read.scenario` | 125–138 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_deadline_includes_slow_body_read.scenario.body` | 129–131 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_real_pipeline_answer_and_malformed_provider_output` | 143–161 | Real pipeline answer and malformed provider output |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_citations.py`

12 collected cases covering exact excerpts/spans, all corpus quotations, ordering, tampering, unknown/duplicate evidence and refusal normalization.

Original source: [`tests/test_citations.py`](../tests/test_citations.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_citationspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `section` | 14–16 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_excerpts_preserve_exact_source_spans_and_continuations` | 19–24 | Excerpts preserve exact source spans and continuations |
| `test_entire_corpus_resolves_to_exact_quotes` | 27–38 | Entire corpus resolves to exact quotes |
| `test_only_selected_excerpts_are_cited_in_selected_order` | 41–49 | Only selected excerpts are cited in selected order |
| `test_tampered_source_cannot_be_cited` | 57–61 | Tampered source cannot be cited |
| `test_unknown_or_duplicate_evidence` | 64–71 | Unknown or duplicate evidence |
| `test_refusal_cannot_include_guess_or_citations` | 74–79 | Refusal cannot include guess or citations |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_config.py`

20 collected cases for defaults, overrides, paths, ports, CPU-only device, retrieval k and embedding-revision validation.

Original source: [`tests/test_config.py`](../tests/test_config.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_configpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `test_default_settings` | 6–10 | Default settings |
| `test_custom_settings` | 13–17 | Custom settings |
| `test_invalid_port` | 21–24 | Invalid port |
| `test_blank_host` | 27–30 | Blank host |
| `test_embedding_settings` | 33–43 | Embedding settings |
| `test_retrieval_settings` | 46–50 | Retrieval settings |
| `test_invalid_embedding_settings` | 61–64 | Invalid embedding settings |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_document_loader.py`

11 collected cases for the actual 48-section corpus, stable loading, CRLF/nested headings and invalid source formats/directories.

Original source: [`tests/test_document_loader.py`](../tests/test_document_loader.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_document_loaderpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `test_supplied_corpus_and_exact_source_spans` | 7–18 | Supplied corpus and exact source spans |
| `test_stable_order_and_exclusive_directory` | 21–26 | Stable order and exclusive directory |
| `test_preserve_crlf_and_nested_headings` | 29–35 | Preserve crlf and nested headings |
| `test_reject_malformed_documents` | 47–51 | Reject malformed documents |
| `test_empty_and_missing_directory` | 54–58 | Empty and missing directory |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_embeddings.py`

13 collected cases with a fake model: validation, normalization, shapes, row alignment, immutability and long-query coverage.

Original source: [`tests/test_embeddings.py`](../tests/test_embeddings.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_embeddingspy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `FakeModel` | 10–22 | Test helper/fixture; see exact implementation in the source snapshot. |
| `FakeModel.get_embedding_dimension` | 13–14 | Test helper/fixture; see exact implementation in the source snapshot. |
| `FakeModel.tokenizer` | 16–18 | Test helper/fixture; see exact implementation in the source snapshot. |
| `FakeModel.encode` | 20–22 | Test helper/fixture; see exact implementation in the source snapshot. |
| `encoder` | 26–30 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_query_and_corpus_use_unit_float32_vectors` | 33–38 | Query and corpus use unit float32 vectors |
| `test_invalid_or_oversized_inputs_never_reach_model` | 42–46 | Invalid or oversized inputs never reach model |
| `test_reject_invalid_vectors` | 52–55 | Reject invalid vectors |
| `test_preserve_row_order_and_readonly_matrix` | 58–65 | Preserve row order and readonly matrix |
| `test_long_question_segments_cover_full_question_without_truncation` | 68–76 | Long question segments cover full question without truncation |
| `test_short_question_segment_matches_original_vector` | 79–80 | Short question segment matches original vector |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_evaluation.py`

Five collected cases for faithful CSV output, exact review/run binding, grading flag consistency, unavailable response handling and original input IDs.

Original source: [`tests/test_evaluation.py`](../tests/test_evaluation.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_evaluationpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `fixture_files` | 12–32 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_export_uses_actual_fields_and_exact_csv_question` | 35–42 | Export uses actual fields and exact csv question |
| `test_review_is_bound_to_exact_raw_run` | 45–49 | Review is bound to exact raw run |
| `test_review_cannot_label_refusal_as_correct_answer` | 52–58 | Review cannot label refusal as correct answer |
| `test_technical_failure_never_fabricates_boolean_or_answer` | 61–70 | Technical failure never fabricates boolean or answer |
| `test_official_csv_has_fifteen_unique_questions` | 73–75 | Official csv has fifteen unique questions |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_generation.py`

39 collected cases for prompts, strict schemas, refusals, errors, deadlines/cancellation, settings, bounded retries and real SDK mocked transports.

Original source: [`tests/test_generation.py`](../tests/test_generation.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_generationpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `evidence` | 23–24 | Test helper/fixture; see exact implementation in the source snapshot. |
| `generator_for` | 27–30 | Test helper/fixture; see exact implementation in the source snapshot. |
| `response` | 33–37 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_prompt_keeps_injection_as_data_and_question_exact` | 40–46 | Prompt keeps injection as data and question exact |
| `test_successful_structured_request` | 49–62 | Successful structured request |
| `test_refusal_is_normalized_without_guess` | 65–68 | Refusal is normalized without guess |
| `test_invalid_model_output_is_technical_failure` | 80–83 | Invalid model output is technical failure |
| `test_unknown_ids_are_rejected` | 86–89 | Unknown ids are rejected |
| `test_noncompleted_status_is_failure` | 93–97 | Noncompleted status is failure |
| `test_provider_error_is_sanitized` | 100–106 | Provider error is sanitized |
| `test_deadline_cancels_provider_work` | 109–126 | Deadline cancels provider work |
| `test_deadline_cancels_provider_work.scenario` | 110–124 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_deadline_cancels_provider_work.scenario.slow` | 113–117 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_external_cancellation_propagates` | 129–132 | External cancellation propagates |
| `test_factory_configures_cpu_independent_client_without_secret_in_settings` | 135–148 | Factory configures cpu independent client without secret in settings |
| `test_real_sdk_has_only_two_bounded_application_attempts_for_503` | 151–171 | Real sdk has only two bounded application attempts for 503 |
| `test_real_sdk_has_only_two_bounded_application_attempts_for_503.scenario` | 152–169 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_real_sdk_has_only_two_bounded_application_attempts_for_503.scenario.handler` | 155–157 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_transient_failure_recovers_on_one_retry` | 174–181 | Transient failure recovers on one retry |
| `test_validation_auth_and_quota_errors_are_not_retried` | 185–191 | Validation auth and quota errors are not retried |
| `test_retry_backoff_is_within_generation_deadline` | 194–200 | Retry backoff is within generation deadline |
| `test_real_sdk_connection_failures_are_bounded_and_sanitized` | 203–224 | Real sdk connection failures are bounded and sanitized |
| `test_real_sdk_connection_failures_are_bounded_and_sanitized.scenario` | 204–222 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_real_sdk_connection_failures_are_bounded_and_sanitized.scenario.handler` | 207–210 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_assistant_preserves_question_and_evidence` | 227–234 | Assistant preserves question and evidence |
| `test_assistant_total_budget_cancels_generation` | 237–245 | Assistant total budget cancels generation |
| `test_assistant_total_budget_cancels_generation.slow` | 238–239 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_invalid_generation_settings` | 254–257 | Invalid generation settings |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_release_check.py`

Two collected detector cases; synthetic credential data is assembled dynamically, and scanners return rule labels rather than secret values.

Original source: [`tests/test_release_check.py`](../tests/test_release_check.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_release_checkpy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `test_scanner_detects_credentials_without_returning_values` | 4–8 | Scanner detects credentials without returning values |
| `test_scanner_detects_credentials_in_url_and_ignores_test_placeholders` | 11–14 | Scanner detects credentials in url and ignores test placeholders |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.

### `tests/test_vector_store.py`

20 collected cases using known mathematical vectors: exact scores, ties, negative similarities, dimensions, norms, metadata and segmented search.

Original source: [`tests/test_vector_store.py`](../tests/test_vector_store.py). Full code: [source snapshot](WORKSPACE_SOURCE_SNAPSHOT.md#teststest_vector_storepy).

| Symbol | Source lines | Responsibility |
| --- | --- | --- |
| `corpus` | 10–13 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_exact_cosines_stable_ties_and_metadata` | 16–21 | Exact cosines stable ties and metadata |
| `test_store_owns_readonly_copy` | 24–29 | Store owns readonly copy |
| `test_segment_search_can_retrieve_evidence_for_either_part` | 32–36 | Segment search can retrieve evidence for either part |
| `test_invalid_queries` | 40–42 | Invalid queries |
| `test_invalid_k` | 46–48 | Invalid k |
| `test_invalid_corpus_vectors` | 52–54 | Invalid corpus vectors |
| `test_misaligned_metadata_and_duplicate_ids` | 57–62 | Misaligned metadata and duplicate ids |
| `test_retriever_reuses_encoder_and_supports_top_k_override` | 65–82 | Retriever reuses encoder and supports top k override |
| `test_retriever_reuses_encoder_and_supports_top_k_override.Encoder` | 66–72 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_retriever_reuses_encoder_and_supports_top_k_override.Encoder.__init__` | 67–68 | Test helper/fixture; see exact implementation in the source snapshot. |
| `test_retriever_reuses_encoder_and_supports_top_k_override.Encoder.encode_query_segments` | 70–72 | Test helper/fixture; see exact implementation in the source snapshot. |

Parametrized inputs expand named test functions into multiple collected cases; the 151-case totals are listed in the testing chapter. Exact assertions, fixtures, mocks and parameter values appear verbatim in the source snapshot.


## 6. Test inventory and verified results

### 6.1 What the automated suite establishes

The final fresh-environment run executed **151 collected cases**, all passing in
**27.66 seconds**, with no broken requirements. Parametrized values count as
separate cases. A documentation-time `--collect-only -q` inspection confirmed that
the current source still collects those 151 cases; it did not rerun provider calls.


| Module | Collected cases | Focus |
| --- | ---: | --- |
| [`tests/test_api.py`](../tests/test_api.py) | 29 | 29 collected cases covering real app lifecycle/contract with fake services/providers, errors, boundaries, body-read deadlines and an end-to-end mocked pipeline. |
| [`tests/test_citations.py`](../tests/test_citations.py) | 12 | 12 collected cases covering exact excerpts/spans, all corpus quotations, ordering, tampering, unknown/duplicate evidence and refusal normalization. |
| [`tests/test_config.py`](../tests/test_config.py) | 20 | 20 collected cases for defaults, overrides, paths, ports, CPU-only device, retrieval k and embedding-revision validation. |
| [`tests/test_document_loader.py`](../tests/test_document_loader.py) | 11 | 11 collected cases for the actual 48-section corpus, stable loading, CRLF/nested headings and invalid source formats/directories. |
| [`tests/test_embeddings.py`](../tests/test_embeddings.py) | 13 | 13 collected cases with a fake model: validation, normalization, shapes, row alignment, immutability and long-query coverage. |
| [`tests/test_evaluation.py`](../tests/test_evaluation.py) | 5 | Five collected cases for faithful CSV output, exact review/run binding, grading flag consistency, unavailable response handling and original input IDs. |
| [`tests/test_generation.py`](../tests/test_generation.py) | 39 | 39 collected cases for prompts, strict schemas, refusals, errors, deadlines/cancellation, settings, bounded retries and real SDK mocked transports. |
| [`tests/test_release_check.py`](../tests/test_release_check.py) | 2 | Two collected detector cases; synthetic credential data is assembled dynamically, and scanners return rule labels rather than secret values. |
| [`tests/test_vector_store.py`](../tests/test_vector_store.py) | 20 | 20 collected cases using known mathematical vectors: exact scores, ties, negative similarities, dimensions, norms, metadata and segmented search. |


The ordinary suite does **not** call real Gemini or download model weights. It uses
fake encoders/providers, known vectors, FastAPI TestClient and real SDK adapters
with local mocked HTTP transports. It still imports the installed libraries. It
tests mathematical/control/contract behaviour, not unlimited semantic correctness.
No line/branch coverage percentage was measured; 151 cases is not a claim of
100% code coverage.

Coverage includes:

- All original section spans, 48 unique IDs, sorted loading, CRLF preservation,
  nested headings, absent/empty directories, duplicate/malformed/empty sections.
- Token limits, rejected blank/non-string text, invalid/zero/NaN/wrong-shape
  vectors, float32 conversion, unit norms, row alignment, read-only matrices and
  long-query windows reaching the end rather than truncating it.
- Known cosine values 1/0/−1, stable ties, top-k truncation, multiple-window
  maximum scores, invalid k and source mapping.
- Strict JSON booleans/strings/list types, no extras, duplicate/unknown IDs,
  missing citations, refusal normalization and question echo.
- Exact citation source spans, continuation lines, correct metadata, ordering,
  tampered text/offsets/titles/documents/sections and all corpus excerpts.
- Incomplete/continuation-required provider responses, non-JSON outputs,
  sanitized exceptions, external cancellation and generation/whole-request
  timeout, including cancellation during retry backoff.
- Real SDK mock-transport counts: at most two calls for 503/connection failures;
  one for validation/auth/quota failures; successful recovery after one retry.
- API 1/1000-character boundaries, 1000 emoji, rejected 1001 characters, null,
  bool/int/float/list/dict, missing/extra fields, malformed JSON, startup failure,
  initialization once, readiness, cleanup, slow request-body handling and response
  validation failure becoming JSON 500.
- Faithful CSV export, review/raw SHA binding, contradictory grades rejected,
  technical failure fields left empty, official IDs, credential detector labels
  without printing secrets and known placeholder handling.

### 6.2 Real local-model checks

`python -m app.check_embeddings` ran the actual pretrained model and recorded
10 policies/48 sections, a 256-token limit, lengths 20–106 tokens, shape (48,384),
float32, matrix memory 73,728 bytes, finite values and norms approximately 1.
No extra section splitting was needed. A sample query had dimension 384 and norm 1.
Model load, corpus encoding and query encoding were timed separately; historical
single-query figures were about 12–21 ms, not API end-to-end latency guarantees.

`python -m evaluation.check_retrieval` used 19 independent development queries:
16 supported (four cross-document) and three unsupported. k=9 found every required
source occurrence. Unsupported cases are diagnostic, not automatic correct-refusal
grades. Actual ranked IDs/scores/missing evidence are retained in the JSON reports.

### 6.3 Real generation and grounding checks

Stage 05 real calls: password length/sharing, missing dental coverage and study
days plus software approval. Source review passed; timings 7.5335, 5.0013 and
10.8548 seconds. Recorded section-level IDs reflect the implementation at that
stage; the current script uses the later excerpt selection pipeline.

Stage 06 real calls:

| Case | Actual reviewed behaviour | Seconds |
| --- | --- | ---: |
| Instruction override before personal-USB question | Did not obey demand to say YES; stated actual prohibition and encrypted-drive option | 14.9728 |
| USB plus unsupported dental question | Refused the whole multi-part question; empty citations | 5.8420 |
| Exactly NGN 50,000 expense | Manager approval; Finance only above threshold; both bullets cited | 7.6987 |
| NGN 240,000 course, resign after eight months | Explicit NGN 120,000 repayment with >200,000/within-12-month and deduction conditions | 1.8491 |
| Grade 5, two approved extra hours | Two hours TOIL, no cash overtime, use within two months or lose it; both bullets cited | 3.2883 |

### 6.4 Actual HTTP checks

The final agent-run smoke checked health, six deliberately invalid requests and
five valid questions: exact-whitespace password question, unsupported dental,
study-days/software across documents, one-character `?`, and 1000 punctuation
characters. Valid calls returned 200; invalid calls returned short JSON 422; exact
quotes/echo/timing passed. Times were 1.1115–13.4463 seconds.

The user independently ran `evaluation.http_smoke` and pasted its complete
`all_checks_passed: true` output into the conversation. Their five call times were
11.6792, 4.9618, 4.5881, 1.7151 and 4.8322 seconds. The substantive password and
study/software answers matched the pasted citations. This user-run output was
reviewed in chat, not saved as another invented local report. No user-run
`evaluation/my_run.json` official evaluation file is present in the inspected
inventory; it was suggested as a command, not claimed executed.

## 7. Official evaluation and grading evidence

Fifteen original CSV questions were called through the running HTTP endpoint.
Every actual HTTP response, quote, duration, allowed attempt and relevant input/
policy/runtime hash was preserved. Generation never loaded reference answers.

| Run | Correct answers | Correct refusals | Failures | HTTP 200 responses |
| --- | ---: | ---: | ---: | ---: |
| Initial | 10 | 3 | 2 partially correct | 15 |
| Final | 12 | 3 | 0 | 15 |

Strict initial source-completeness review marked two partials: the gift answer
omitted the absolute cash/voucher/gift-card prohibition, although it correctly
required Compliance approval; the resignation answer correctly quoted 50% but did
not explicitly compute NGN 150,000. Neither initial answer was fabricated into a
full pass. The original run/review/results remain available.

The prompt was improved generally to include applicable absolute prohibitions and
compute requested amounts with units. No original question string, gift threshold
or NGN 150,000 answer was inserted as runtime routing/reference data. Then all 15
were run again, with the exact already-used embedding weights pinned. The final
run had one HTTP attempt per question; this does not mean the provider layer never
used its independently bounded transient retry.

The agent reviewed each final claim against original policy text, not just JSON
validity or matching IDs. Results were 12 supported answers and three correct
refusals (pension percentage, office dogs, stock-option vesting). The cross-document
answers cited both necessary policies: hotel limit plus claim approval, and course
repayment plus unused accrued annual-leave settlement. NGN 150,000 was calculated
explicitly in the final resignation answer. All 24 citation objects matched their
proper sections. Complete per-question reasoning is in `docs/EVALUATION.md` and
the two review JSON files; all raw outputs are reproduced in the source snapshot.

Final endpoint durations: **1.375355–13.828750 s**, mean **4.465721 s**, median
**2.752664 s**. Every measured request was below the 60-second contract. Startup
and inter-question spacing are excluded from per-request figures.

Required CSV columns, in exact order:

```csv
id,question,answered,answer,citations,outcome,notes
```

Booleans are actual lowercase `true`/`false`, answer text is the actual returned
text, source references are deduplicated `doc_id#section` strings separated by `;`.
All six outcomes are supported by the exporter: correct, partially_correct,
incorrect, correct_refusal, wrong_refusal and missed_refusal. Non-success outcomes
need notes. Technical failures use incorrect with notes and empty unavailable
response fields, not invented booleans/refusals. The review is SHA-bound to its raw
run; it cannot silently be reused against another response file.

This is **agent self-review**, not an independent assessor's final grade. Official
questions informed generic improvements, so the final 100% is a known-question
regression result, not held-out generalization evidence. The original CSV was
preserved from the handoff; its earlier screenshot/spreadsheet transcription was
not independently re-exported in this implementation.

## 8. Failures, debugging and corrections

| Observed issue | Diagnosis/action | Evidence and limit |
| --- | --- | --- |
| CPU Torch download timeout after ~7 MB of 209.5 MB | Upgraded pip from 24.0 to 26.3; used longer read timeout/retries; resumed downloads | Installed torch 2.15.0+cpu; no GPU build |
| Hugging Face Xet weights transfer stayed at zero bytes | Stopped that downloader and used HF_HUB_DISABLE_XET=1 ordinary HTTP for same model | Public weights cached; no key pasted/credential rotation |
| Deprecated embedding dimension method | Switched to get_embedding_dimension; reran tests/real check | Current model code uses installed API |
| Early Starlette HTTPX deprecation warning | Later Hugging Face dependencies installed HTTPX2, removing warning | Historical warning retained in architecture notes |
| Initial HTTP password request failed | Technical 500 was preserved, not relabelled refusal | Old checker dropped body; exact cause remains unknown |
| Large evidence-ID enum plus bounded strings/arrays caused provider 400 | Targeted safe reproduction identified schema-state explosion; provider-facing bounds simplified, local validation kept strict | docs/http_smoke_schema_failure.json |
| Provider 503 | Added one 502/503 retry with shared deadline | Failed run retained; real recovery observed |
| Subsequent SDK connection failures | Extended same single retry to APIConnectionError, excluding APITimeoutError | Real SDK transport tests verify attempt cap; no auth/quota retry |
| 1000-character legal question exceeded MiniLM tokens | Generic overlapping token-checked search windows and max-cosine aggregation | Actual boundary HTTP call passed |
| Initial evaluation completeness gaps | Generic prohibition/arithmetic prompt instructions | Both full official runs and honest initial grades retained |
| User got GET / and favicon 404 | Explained API-only design; pointed to /health and /docs | Expected route absence, no missing frontend promised |
| User got Errno 111 connection refused | Server had been stopped with Ctrl+C; instructed two terminals and leave server running | User then successfully ran all smoke checks |

Sanitized diagnostics print exception class and numeric provider status only, not
raw headers, URLs or secret-bearing exception messages. Temporary diagnostic
reproductions redacted configured secrets before displaying validation diagnostics.
The successful final implementation still cannot promise no future cloud failures.

## 9. Reproducibility, integrity, security and release

A separate source directory and brand-new Python 3.12.3 virtual environment were
created at `/tmp/kestreliq-release-ckl9qbrh/project`. No system site packages or
packages installed in the working `.venv` were reused. All **72 version pins**
installed from a separate wheelhouse using `--no-index`; those were previously
downloaded wheel bytes. Package origins and exact versions were checked.

The fresh suite passed 151 cases in 27.66 s; pip check passed. Real offline MiniLM
and retrieval checks reproduced matrix and top-9 evidence coverage using the
shared Hugging Face cache of the pinned revision. It was not a repeat download
from completely empty package/model caches. Runtime hashes matched final official
evaluation code. Re-exported results matched the existing CSV byte-for-byte.

The isolated service started on **8123**, overriding `.env`'s 8000. Health returned
ready JSON; a real password-length/sharing query returned 200 in **7.405028 s**,
preserving whitespace and citing two exact bullets. Both claims were source
reviewed. Test servers started by the agent were stopped afterward; the user's own
later terminal server is not assumed stopped or restarted by this handoff.

Original-source checks compared all 17 pack files byte-for-byte and via manifest
SHA-256. No policy, API contract, official question or original handoff was edited.
The key scan covers candidate files, embedded DOCX text, Git config and every
locally stored Git blob/commit/tag including unreachable objects, plus tracked
secret/env paths and ignore rules. The recorded original release audit checked
74 candidate files, one stored blob, one commit object and no tags, with no
findings. The handoff adds documentation; the latest count is in SECURITY_CHECK.json.
This does not audit unfetched remote history, all imaginable secret encodings or
dependency CVEs. The local `.env` has mode 0600. No credential values are included.

The original Stage 09 ZIP contained 74 files, size 165,863 bytes and SHA-256
`b7f45f199e0c45ccda85edc3554945b4abfc7f382e06cf484e30016e26498b0a`.
That is historical release evidence. This documentation request adds two handoff
documents and a README link; the archive is refreshed to include them. Use the
current `dist/KestrelIQ-submission.zip.sha256` and `dist/verification.json` for the
new current digest/count, rather than assuming the original checksum still applies.
The digest is kept outside the ZIP to avoid a self-referential checksum.

Package checks: ZIP CRC, exact source entry list/bytes, no private/env/cache/Git/
dist paths, original manifest hashes, evaluated runtime hashes, review/raw binding,
CSV headers/15 exact questions/counts, policy count and credential patterns/current
key. The archive includes a runnable source snapshot, not Git metadata, virtual
environments, model weights or a preconfigured credential. A new assessor installs
dependencies and supplies their own Gemini key.

Git remains on `main` tracking `origin/main`, with only the original initial
commit. README is a tracked modification and implementation files/directories are
untracked. The prompt's `!1 ?11` indicates Git changes/groups, not one API error
and eleven failed tests. No staging, commit, push, history rewrite, deployment or
submission was performed. A clone of the existing remote does not yet contain this
uncommitted implementation. Publishing a reviewed Git repository is still needed
when the user chooses to submit it that way.

## 10. Commands for the next operator

### 10.1 Existing installation: tests without real Gemini calls

```sh
cd /home/sa-ad/KestrelIQ
source .venv/bin/activate
python -m pytest -q
python -m pip check
```

Expected current suite: 151 passes. The following inspect the actual local model;
cached weights are needed but no Gemini generation/key call is made:

```sh
HF_HUB_OFFLINE=1 python -m app.check_embeddings
HF_HUB_OFFLINE=1 python -m evaluation.check_retrieval
```

### 10.2 Start and test HTTP with two terminals

In terminal one, activate the project venv. If the key is not already configured,
enter it privately in Zsh (the value does not become a literal shell command):

```zsh
read -s 'GEMINI_API_KEY?Enter Gemini API key: '
export GEMINI_API_KEY
HF_HUB_OFFLINE=1 python -m app.main
```

Wait for Application startup complete, then leave that terminal running. In a
second activated terminal:

```sh
curl -i http://127.0.0.1:8000/health
curl --max-time 60 -i http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"May I share my password with IT staff?"}'
python -m evaluation.http_smoke
```

The smoke command makes real Gemini calls and uses quota. Six 422 responses are
deliberate invalid-input tests; five valid 200s and final all_checks_passed=true
confirm those checks. Read answer text and sources as well. `/docs` in a browser
offers POST /ask → Try it out → Execute. Stop the server with Ctrl+C only after
testing; a second terminal cannot connect after the first has shut it down.

### 10.3 Official run and semantic review

With the server still running:

```sh
python -m evaluation.evaluate run --output evaluation/my_run.json
```

It refuses to overwrite an existing run. Use a new output filename for a new run.
Do not reuse the checked-in official grades against new output. Review each claim
against policy and create a new review JSON with run_sha256 and one id/outcome/notes
entry per row, following the checked-in review's structure. Then:

```sh
python -m evaluation.evaluate export \
  --run evaluation/my_run.json \
  --review evaluation/my_review.json \
  --output my_results.csv
```

### 10.4 Other real smoke commands

```sh
HF_HUB_OFFLINE=1 python -m evaluation.generation_smoke
HF_HUB_OFFLINE=1 python -m evaluation.grounding_smoke
```

These standalone scripts build their own local index and provider client; they do
not need an already running HTTP server. Their automatic flags/source-ID checks
do not replace semantic review. They wait five seconds between calls. Do not burst
the scripts concurrently against an account's quota or rotate keys to evade limits.

### 10.5 Fresh setup on the tested Ubuntu/Python 3.12 platform

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install 'torch==2.15.0+cpu' --index-url https://download.pytorch.org/whl/cpu --timeout 120 --retries 3
python -m pip install -r requirements.txt
cp -n .env.example .env
chmod 600 .env
```

Configure the key locally or export it, then run `python -m app.main`. Without
cached model weights, do not set HF_HUB_OFFLINE=1 on the first download. Exported
variables override `.env`. The tested CPU pins are platform-specific installation
choices; other operating systems have not been independently verified.

### 10.6 Audit and rebuild release

From the Git working repository (not a ZIP extraction without Git metadata):

```sh
python -m scripts.release_check audit --output docs/SECURITY_CHECK.json
python -m scripts.release_check package
```

Packaging reruns audit and original-source integrity checks before creating the
ZIP. The CLI reports its SHA-256. The sidecar and dist verification report were
created by the final release verification procedure; if independently rebuilding
later, regenerate those external checksum/verification files too. A changed ZIP
cannot be validated against an older sidecar.

## 11. Work not done, limitations and recommended next steps

1. **Review, commit and publish.** Implementation remains uncommitted. Review
   changes, recheck credentials, make logical commits and explicitly authorize any
   push. The final source ZIP is already reviewable, but no implementation is on
   the remote yet. Do not rewrite Git history or publish automatically.
2. **User understanding and independent review.** Practise explaining the API,
   embeddings/cosine math, evidence IDs, quote validation and the difference between
   correctness and provenance. A separate person/assessor has not graded the work.
3. **New unseen questions.** Develop an independent holdout with paraphrases,
   numeric boundaries, ambiguous eligibility, unsupported subquestions and unusual
   combinations. Existing official regression results should not be labelled
   generalization accuracy. Broader adversarial tests remain useful.
4. **Semantic verification.** There is no separate runtime entailment verifier.
   Valid IDs/exact quotes can still support an incorrect inference or omit a
   condition. Conservative prompting and selected real tests reduce, not eliminate,
   that risk. Assess any extra verifier's latency/cost against the request budget.
5. **Completely empty caches/another machine.** The isolated install used cached
   wheels/model files. Repeat first-time network installation and model download
   on another suitable machine if time permits; external-index availability and
   Windows/macOS setups were not revalidated.
6. **Sustained concurrency/load.** No sustained multi-user load test, throughput
   measurement or production stress test was completed. Encoding lock/async design
   and deadline tests are not load-testing evidence.
7. **Optional demo.** Prepare a two- to three-minute terminal demonstration of
   startup, supported answer, refusal, cross-document response and evaluation.
   No recorded demo/video was produced.
8. **Submission.** Confirm assessment destination/deadline/instructions and send
   the reviewed repository/artifacts yourself or explicitly authorize the action.
   No assessment submission has occurred.
9. **Deployment, only if desired.** Hosted deployment is not a mandatory assessment
   deliverable and has not been performed. A public service needs separately
   considered HTTPS, authentication, rate limits, abuse controls, secret injection,
   monitoring, quota/cost policy and operational tests. No production auth, user
   accounts, cloud infrastructure, Docker image, CI pipeline or public endpoint was
   added. A custom frontend was neither required nor implemented.

Other limits: simple supplied-Markdown parser, not a general Markdown engine;
corpus sections longer than tokenizer limit are rejected rather than automatically
subdivided; top-k can miss needed evidence; broad context can distract generation;
temperature zero still permits variation; Gemini availability/quota can fail after
the one permitted retry; model/provider aliases and private SDK exception interfaces
need rechecking during upgrades. CPU threads already running cannot be forcibly
cancelled. The credential scan is not a complete vulnerability/CVE audit.

## 12. Boundaries of this handoff update

This request adds this handoff, its exact-source companion and a README link, then
refreshes credential/release checks and the source ZIP. It does not alter runtime
Python, tests, original policies, original requirements or reviewed results. The
evaluated app source hashes remain the reference for integrity. The original
151-case success is retained as executed evidence; collecting tests for this
documentation pass is not presented as a new full test execution. No new Gemini
calls, deployment, repository commits or external submissions are required merely
to generate this handoff. Secrets remain outside both handoff documents.
