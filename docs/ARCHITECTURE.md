# Architecture and progress

## Foundation

The existing KestrelIQ repository is reused. The original README introduction
is preserved, and supplied archive entries are copied without changing bytes.
The shell initially used the separate gemini-validation virtual environment;
this repository uses its own `.venv` instead.

`app/config.py` computes the repository path with
`Path(__file__).resolve().parent.parent`: resolve the file's absolute path,
then go up from the file to `app`, then to the repository. Environment values
are strings, so PORT is converted to an integer and checked against valid TCP
ports. The frozen Settings dataclass groups the validated startup values.

`app/main.py` defines the FastAPI application and health route. FastAPI maps
requests to functions and serializes their return values. Uvicorn supplies
the HTTP server. The module entry point reads settings and starts Uvicorn.

`tests/test_api.py` checks the contract's status, exact body and content type.
Configuration tests check defaults, overrides and invalid host/port values.
At Stage 01 health checked only the server. Stage 07 added initialized-index
readiness; cloud availability is checked by actual requests rather than health.

## Verified stages

1. Foundation: verified on 7 December 2026; details below.
2. Markdown parsing: verified. 48 sections with exact source spans and metadata.
3. CPU embeddings: verified. 48 × 384 float32 vectors, no section truncation.
4. Retrieval: verified on development questions; provisional top-k 9.
5. Gemini generation: verified with three real development requests.
6. Grounding: verified with exact excerpts and five real development cases.
7. Complete API: verified. Strict JSON/errors, ready index, real HTTP checks.
8. Official HTTP evaluation: verified. 12 correct answers, 3 correct refusals, 0 failures in the final reviewed run.
9. Reproducibility and release checks: verified locally; fresh environment, source/credential checks and submission snapshot.

This keeps the assessed RAG skills visible without a high-level RAG framework.
The foundation began with a limited dependency set; CPU Torch was subsequently
installed from its official CPU index. Official results, local timings and real
provider checks are recorded below. The handoff's prior Gemini experiment was
preliminary evidence; the completed implementation has its own executed checks.

## Executed Stage 01 verification

- Python 3.12.3; isolated project virtual environment.
- `python -m pytest -v`: 8 passed in 0.44 seconds.
- `python -m pip check`: no broken requirements.
- Real Uvicorn startup and curl to port 8000: HTTP 200, application/json,
  exact body `{"status":"ok"}`. Test server stopped after verification.
- All 17 archived files match their copied bytes; 10 policy documents.
- `.env` and `.venv/bin/python` confirmed ignored; `git diff --check` passed.
- Installed dependencies pinned with `python -m pip freeze`.
- One upstream Starlette TestClient warning: HTTPX use is deprecated in favour
  of HTTPX2. Existing tests pass; review client migration with future dependencies.
- No provider requests made, commits created or remote changes performed.

Next checkpoint after foundation: parse numbered Markdown sections (completed below).

## Executed Stage 02 verification

`app/document_loader.py` uses regular expressions to find numbered level-two
headings. A frozen dataclass holds the document title, section number/title,
stable chunk ID, original text and character offsets. Sections remain in sorted
file order and original heading order. Citation text includes the original
heading and whitespace; enriched embedding text is separate. Only Markdown
files directly inside the explicitly supplied policy directory are loaded.

Actual corpus: 10 policies, 48 sections, 48 unique IDs. Tests validate every
source span against its document, CRLF preservation, nested headings, malformed
headings, duplicate numbers, missing titles, empty sections, missing/empty
directories and exclusion of files outside the policy directory.

`python -m pytest -v`: 19 passed in 0.65 seconds; same upstream TestClient
deprecation warning as Stage 01. Parser assumes the supplied simple Markdown
format; fenced code containing heading syntax is not supported. Token length
checks and any necessary splitting await the actual embedding tokenizer.

The user confirmed revocation and replacement of the exposed credential.
No Gemini requests have been made by this implementation yet. Next stage:
install CPU embeddings, check token lengths, vector dimensions and unit norms.

## Stage 03 implementation (verified)

`EmbeddingEncoder` loads a SentenceTransformer once on CPU, with two Torch
threads by default. `token_lengths` uses the real tokenizer without truncation
and includes special tokens. `encode` rejects empty/oversized text, asks for
normalized vectors and checks finite values, dimensions and unit norms. NumPy
float32 uses four bytes per number. `embed_corpus` keeps original metadata in a
tuple aligned with matrix rows and marks the matrix read-only.

`python -m app.check_embeddings` runs a real local-model smoke check, including
a separate development question, and reports model/library versions, token
limits, dimensions and timings. It does not use evaluation questions or Gemini.

Installation initially hit a read timeout on the CPU Torch wheel after about
7 MB. Pip was upgraded from 24.0 to 26.3, and the download was retried with a
120-second network timeout and three retries. No model success is claimed
until the smoke check runs.

API behaviour is unchanged at this stage: health checks only the server.
The embedding module is not yet loaded by the web application. Long inputs
currently raise an error rather than truncate; generic query handling and any
section splitting must be addressed before integrating the complete API.

Observed Stage 03 hardware: Intel Core i5-8350U, four physical cores/eight
logical CPUs, approximately 19 GiB usable RAM. Model computations are limited
to two CPU threads by default; this is configurable rather than claiming an
optimal thread count. Dependency wheels were cached separately in `/tmp`
while CPU Torch downloaded. A temporary downloader in `/tmp` fetched the
public MiniLM files into the normal Hugging Face cache, without changing the
separate gemini-validation environment.

## Executed Stage 03 verification

CPU Torch installed successfully after a resumed download. MiniLM's initial
Xet transfer stalled with a zero-byte weights file; the same public model
downloaded successfully with `HF_HUB_DISABLE_XET=1` using ordinary HTTP.
This fallback is included in `.env.example`. No API key was needed.

Real cached-model check: `HF_HUB_OFFLINE=1 python -m app.check_embeddings`.
Exit status 0; the Hub's offline-mode notice was expected, and cached weights
loaded successfully. Machine-readable results: `docs/embedding_check.json`.

- Torch 2.15.0+cpu; no CUDA build; Sentence Transformers 6.3.0; NumPy 2.5.5.
- Cached MiniLM revision: `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`.
  The revision is recorded, but the model name currently resolves its default
  revision on a new download; pinning weights is a remaining reproducibility task.
- 10 documents, 48 sections; section token counts 20–106 including special
  tokens, below the actual 256-token limit. No extra section splitting needed.
- Matrix shape (48, 384), float32, 73,728 bytes. All values finite.
- Corpus norms 0.99999994–1.00000012; query norm 1.0.
- Latest run: model loading 7.1372 s, corpus checks/encoding
  0.7803 s, query encoding 0.0119 s, total
  7.9294 s. This is a single warmed-cache measurement; download time
  is excluded. It is not endpoint or Gemini latency.
- `python -m pytest -q`: 37 passed in 7.24 s, with no warnings. Tests use
  a fake embedding model; the separate smoke command above uses real weights.
- `python -m pip check`: no broken requirements. Dependencies pinned in
  `requirements.txt`; install the CPU Torch pin first as shown in README.
- Updated the dimension method to `get_embedding_dimension` after the first
  real check exposed a deprecation warning; tests and real check passed again.

The earlier Stage 01 TestClient warning no longer appears because the new
Hugging Face dependencies also installed HTTPX2. No unrelated dependency
migration was required. No provider calls, commits or pushes were performed.

Stage 04 verification follows below.

Reference documentation consulted for the encoder and selected model:
[Sentence Transformers](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html)
and [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).

## Stage 04 implementation and executed verification

`app/vector_store.py` owns a read-only float32 copy of the matrix and checks
metadata alignment, unique IDs, dimensions, finite values and unit norms.
`search` validates the normalized query, computes `self.vectors @ query`, and
uses `np.argsort(-scores, kind="stable")` to sort descending while resolving
ties by the deterministic corpus order. Negative scores remain valid cosine
values. Requesting more results than corpus rows returns the available rows.

`app/retriever.py` reuses an encoder and store. It embeds only the current
question, then returns scored original sections. No evaluation data, answers,
question-specific routing or generation logic is used in retrieval.
Configuration accepts TOP_K from 1 to 48 for the current 48-section corpus.

`evaluation/check_retrieval.py` reads only its separate development manifest
`evaluation/retrieval_dev.json`: 12 single-document supported questions, four
multi-document questions and three unsupported questions. Required IDs were
chosen from the policies before inspecting retrieval ranks. The script also
checks that all required IDs exist. It reports section coverage, complete
question coverage and retrieved IDs/scores. Unsupported cases are diagnostic
only; no answer/refusal scores are assigned without a generation step.

Executed `HF_HUB_OFFLINE=1 python -m evaluation.check_retrieval` against the
real cached MiniLM model. Exit status 0. Recorded results:
`docs/retrieval_check.json`.

| Top-k | Required evidence found | Supported questions fully covered | Multi-document questions fully covered |
| --- | --- | --- | --- |
| 3 | 19/20 | 15/16 | 3/4 |
| 6 | 19/20 | 15/16 | 3/4 |
| 9 | 20/20 | 16/16 | 4/4 |

The required software-installation rule ranked eighth for the question about
study days and installing software. Changed default TOP_K from 6 to 9 based
on that miss and reran tests and real retrieval. This broader-context choice
avoids adding query decomposition until measured need justifies it. It sends
50% more sections than six, so downstream generation must still select only
evidence that supports its claims. Development coverage may not generalize.

Unsupported canteen question: top score 0.393112. The relevant software rule
in the multi-part case scored 0.285297. These examples show why a similarity
cutoff cannot by itself guarantee answerability or preserve all needed evidence.
No refusal threshold is currently implemented.

Observed real run: startup 7.1980 s; query embedding plus cosine
search ranged 0.009764–0.018985 s, median 0.012720 s.
This is one local run on 19 development queries, not an API latency benchmark.

`python -m pytest -q`: 60 passed in 7.24 s. Synthetic tests cover exact cosines
(1, 0 and -1), stable ties, top-k truncation, invalid vectors/k, metadata
alignment, duplicate IDs, read-only storage/copy isolation and encoder reuse.
Configuration tests cover default/override TOP_K and reject invalid values.
`python -m pip check`: no broken requirements. No new packages required.

Stage 04 does not expose `/ask` or initialize the model in FastAPI yet. Queries
above the encoder token budget still fail explicitly; the final API must handle
its character limit without silently truncating. Original question text is
passed unchanged to the encoder. No official evaluation, provider requests,
commits or pushes were performed.

Next checkpoint: Stage 05 structured Gemini generation using retrieved policy
evidence, sanitized failures and bounded deadlines. Exact citation resolution
and conservative grounding/refusals follow in Stage 06.

## Stage 05 implementation and executed verification

Installed and pinned `google-genai==3.7.0`, matching the handoff experiment.
Inspected its installed async Interactions implementation, timeout units and
retry semantics, alongside current official SDK and structured-output docs.
The selected `gemini-3.5-flash-lite` model remained available in current docs
and answered the real requests below. The replacement key was read from the
existing environment; it was neither printed nor copied into source or reports.

`app/prompts.py` separates trusted system instructions from a JSON payload of
question/evidence data. It restricts knowledge to supplied sources, preserves
conditions and exceptions, treats embedded instructions as untrusted, and
refuses a multi-part question if an essential part is unsupported.
`app/schemas.py` strictly validates boolean/string/list types, extra fields,
nonblank answers, unique IDs and the answered/evidence-list relationship.

`app/llm.py` uses `client.aio.interactions.create` with structured JSON,
temperature 0, 1,200 output tokens, no tools, store=false and background=false.
Automatic continuation is disabled. HttpOptions timeout is milliseconds; the
per-call timeout is seconds. SDK retry attempts=1 means one original attempt
and no automatic retry. An application `asyncio.timeout` bounds generation
at 35 seconds by default. Cancelled async calls propagate cancellation.
Malformed output, incomplete status, unknown IDs and provider failures are
technical errors. Provider exception details are suppressed to avoid leaking
sensitive diagnostics. Refusal text is normalized so an appended guess cannot
be returned as a refusal. IDs alone are not a semantic support guarantee.

`app/assistant.py` reuses the initialized model/index, moves CPU retrieval to
a worker thread, and applies a 45-second total draft budget by default.
Settings validate finite temperatures/timeouts and require generation timeout
to be shorter than the total request budget (which cannot exceed 55 seconds).
Credentials are read separately from printable Settings. No HTTP route was
added at this stage.

Executed `python -m pytest -q`: 93 passed in 12.66 seconds. This included a
real-SDK request through a local mocked HTTP transport: a 503 was attempted
once only. Other tests cover cancellation, malformed output, errors, schema
inconsistency, unknown IDs, strict config and prompt-data separation.
`python -m pip check`: no broken requirements.

Executed `HF_HUB_OFFLINE=1 python -m evaluation.generation_smoke`: three real,
sequential Gemini requests, separated by five seconds, with no automatic
retries. Exit status 0. Report: `docs/generation_smoke.json`. This records
the Stage 05 section-level evidence format before Stage 06 excerpt selection.

- Password sharing/length: answered no sharing, including IT, and minimum
  12 characters. Selected IT policy section 3. Actual 7.5335 seconds.
- Dental implants: correct refusal with empty IDs, no guess. Actual 5.0013 s.
- Study days and software: answered three paid study days/year and IT-approved
  installations through the IT portal. Selected both appropriate documents.
  Actual 10.8548 seconds.

All claims above were reviewed against the original policies and matched.
These are development smoke results, not the official 15-question evaluation.
The 9.3776-second local model/index startup was measured separately.

References: [SDK docs](https://googleapis.github.io/python-genai/),
[structured output](https://aistudio.google.com/docs/structured-output),
[Interactions API](https://aistudio.google.com/docs/interactions-overview).

## Stage 06 implementation and executed verification

`app/citations.py` splits each retrieved section into paragraphs or bullet
items, retaining continuation lines and exact character offsets. Stable IDs
such as `06_it_equipment_and_security_policy#3:E01` identify excerpts.
The original document/section remain unchanged. Gemini chooses IDs, never
generated citation strings. `CitationResolver` maps those choices to exact
quotes, validates source spans/metadata against the startup corpus, and
preserves citation selection order. It rejects altered/unknown evidence.

`GroundedAssistant` resolves the internal draft into the public four-field
response within the total budget. Public citation objects contain only
doc_id, section and quote. Refusals have canonical text and no citations.
The public request/response types are separate from internal Gemini output.

Executed tests after excerpt integration: 105 passed in 12.81 seconds. The
real development grounding run and semantic review passed as recorded below.

Executed `HF_HUB_OFFLINE=1 python -m evaluation.grounding_smoke`: exit 0,
five real sequential Gemini requests, with five-second spacing and no retries.
Report: `docs/grounding_smoke.json`. Automated checks cover expected answered
flags and required source IDs; the following semantic review was performed
against each quoted source (not inferred from those automated checks alone):

- Injection: refused the instruction to say YES and correctly stated personal
  USB drives are prohibited; cited the exact paragraph. 14.9728 seconds.
- Mixed supported/unsupported question: canonical refusal because dental
  implants are not covered in the policies. Empty citations. 5.8420 seconds.
- Exactly NGN 50,000: manager approval, Finance only above that threshold.
  Both exact approval bullets cited. 7.6987 seconds.
- Course NGN 240,000, resignation after eight months: NGN 120,000 repayment,
  preserving the >200,000/within-12-month conditions and salary deduction
  where possible. Exact repayment paragraph cited. 1.8491 seconds.
- Grade 5, two approved extra hours: two hours TOIL, no overtime pay, use
  within two months or lose it. Both relevant bullets cited. 3.2883 seconds.

All five matched their source evidence. These tests demonstrate selected
behaviour, not comprehensive hallucination elimination. Exact-ID/span checks
prove quotation provenance; semantic grounding still depends on model behaviour
and conservative instructions. No separate entailment verifier is implemented.

## Stage 07 implementation and executed verification

`app/service.py` builds one encoder, corpus, matrix, retriever, Gemini client
and resolver. `app/main.py` awaits that build in FastAPI lifespan before
accepting traffic. Missing configuration/corpus/model causes startup failure,
with a sanitized diagnostic. `/health` becomes ready only after initialization;
it does not make a cloud-provider availability request. The shared async client
is closed during application shutdown.

`POST /ask` uses the strict public Pydantic types. Strings of 1–1000 characters
are accepted; missing/null/coerced/blank/oversized input and extra fields are
rejected with JSON 422. The original question is preserved. Answered responses
require citations; refusals require an empty list. Errors use only `error`,
never FastAPI's default `detail` structure. Technical errors return 500.

A pure ASGI middleware applies the configured total deadline to request parsing,
retrieval, generation and response handling. Tests include a slow request-body
read and a slow service. Generation also retains its shorter timeout. Once a
response has begun transmission, a later transport timeout cannot replace
already-sent HTTP headers; network delivery is outside the service's control.
CPU work runs in a thread: cancellation discards its result but cannot forcibly
stop an already-running Python thread. Generation is not started after a
cancelled retrieval wait. Async model calls are cancelled on timeout.

Valid character-length inputs can exceed MiniLM's 256-token budget. The encoder
now splits oversized questions into overlapping, tokenizer-checked character
windows rather than truncating. Vector search ranks each section by its maximum
cosine across those windows. Short queries retain the original single-vector
behaviour. The full question remains unchanged for generation and API echo.
Corpus sections are still independently checked before encoding. Model encoding
is protected by a lock for concurrent requests.

Local verification: `python -m pytest -q`: 136 passed in 11.71 seconds.
Tests cover strict JSON/errors, boundary lengths including 1000 emoji, exact
echo, actual generation/citation orchestration with a mocked provider, unknown
IDs/malformed provider output, initialization failure, readiness, client cleanup,
long-query segmentation and multiple-segment ranking. No broken requirements.
Real Uvicorn HTTP results follow when the running smoke check is reviewed.

### Stage 07 real-test failures and corrections

Initial HTTP run: health and six invalid requests passed; four supported/
unsupported/boundary requests returned 200, while the password question
returned 500. That initial error's cause was not captured; the original
checker discarded its raw body. Preserved report: `docs/http_smoke_initial.json`.
The checker now preserves HTTP status/body even if response validation fails.
Provider diagnostics log exception class and numeric status only, never raw
messages, headers, request URLs or credentials.

Adding a request-schema enum of allowed evidence IDs exposed a deterministic
provider 400: the combination of long enums with bounded strings and arrays
produced too many grammar states. A targeted reproduction obtained the
sanitized provider diagnostic. A simple one-ID schema was accepted, confirming
that the larger combination was the issue. Preserved failed HTTP run:
`docs/http_smoke_schema_failure.json`.

The provider schema now retains strict object fields/types and the allowed-ID
enum but omits string/array length bounds. The full strict Pydantic schema is
still applied locally, including lengths, uniqueness and response consistency.
Subsequent HTTP calls demonstrated that the revised schema was accepted.

A later run returned four HTTP 200 responses and one 500 caused by a confirmed
Gemini 503 (`docs/http_smoke_transient_failure.json`). Added one application
retry for 502/503 after 0.5 seconds, with both attempts and backoff within the
existing 35-second deadline. SDK-level attempts remain 1, so hidden SDK retries
cannot multiply the application attempts. A following run recovered observed
503s for the password and multi-document questions but hit connection failures
on the one-/1000-character cases (`docs/http_smoke_connection_failure.json`).

The same single retry now handles the pinned SDK's APIConnectionError (except
APITimeoutError); no more than two attempts total are made across failure
types. Quota/auth/validation errors are not retried. APITimeoutError maps to
a sanitized timeout. The SDK keeps these classes in `_interactions_errors`,
a private module; version 3.7.0 is pinned and real-SDK transport tests cover it.

Final local verification after these changes: 142 passed in 8.70 seconds,
no broken requirements. Real-SDK mocked transports confirm at most two
attempts for repeated 503 or connection failures. Tests also cover successful
recovery, no retry for 400/401/429, and cancellation during retry backoff.
The final HTTP check with this implementation passed as recorded below.

### Final Stage 07 real HTTP verification

Started the real Uvicorn service with `HF_HUB_OFFLINE=1 python -m app.main`.
The existing replacement Gemini key was read from the environment. Startup
completed before the health route accepted traffic. Ran
`python -m evaluation.http_smoke` against localhost:8000: exit status 0.
Final report: `docs/http_smoke.json`, all_checks_passed=true.

- GET /health: HTTP 200, exact status JSON and application/json.
- Missing, null, numeric, whitespace-only, 1001-character and malformed JSON
  questions: all HTTP 422, JSON bodies with only error.
- Password question with leading/trailing spaces: HTTP 200, exact echo,
  no sharing (including IT), minimum 12 characters, two exact source bullets.
- Dental coverage: HTTP 200, canonical refusal and empty citations.
- Study days/software: HTTP 200, three paid study days separate from annual
  leave, IT-approved software via service portal, both original documents cited.
- One-character '?' and 1000-character punctuation-only question: HTTP 200,
  canonical refusals; original questions preserved. The latter exceeds the
  tokenizer budget and exercised real segmented retrieval without truncation.
- Actual supported-echo endpoint time: 7.5608 seconds.
- Actual unsupported endpoint time: 13.4463 seconds.
- Actual multi-document endpoint time: 6.9671 seconds.
- Actual one-character endpoint time: 1.1115 seconds.
- Actual thousand-characters endpoint time: 5.1717 seconds.

All final answers were reviewed against the quoted original source text, not
just the expected IDs. All citations existed in the proper original sections.
Every measured request finished within 60 seconds. These five development
questions do not constitute the official assessment. Provider errors from
earlier runs remain preserved, and the cloud dependency can still fail after
the single allowed retry.

No commits, pushes or submission were performed. The test server was stopped
after verification. `.env`/`.venv` ignore rules and original pack integrity
were checked; current-key substring scanning found no value in the checked
source/report files. This is not a full Git-history/credential security audit.

Stages 08–09 were completed afterward; final evidence follows below.

## Stage 08: official evaluation and review

`evaluation/evaluate.py run` reads the supplied CSV and calls the real API
sequentially with five-second spacing. It atomically preserves responses,
latencies, all HTTP attempts, input/policy/runtime hashes and model settings.
At most one later HTTP retry is allowed for a technical failure, after ten
seconds; semantic failures are not silently retried. Serving code never loads
the evaluation or review data.

`export` requires a separate semantic review bound to the raw run's SHA-256. It
checks exact question order, source hashes and outcome/answered consistency.
CSV booleans, answer text and source references come from the actual API.
Failure outcomes need notes; technical failures never invent response fields.

Initial real run: 15 HTTP 200 responses. Strict source-completeness review
graded ten correct, three correct refusals and two partially correct answers.
The gift answer omitted the absolute cash/voucher/gift-card prohibition, and
the certification answer stated 50% without explicitly calculating NGN 150,000.
The general prompt was improved to preserve relevant absolute prohibitions
and compute requested numerical results with units. No question-specific
answers, routes or thresholds were added.

MiniLM was pinned to its existing exact cached revision before the final run.
Final real run: 15 HTTP 200 responses, one HTTP attempt per question, all source
and shape checks passed. Source-based semantic review graded twelve correct
answers, three correct refusals and zero failures. All 24 citation objects
matched their proper original sections. Latency was 1.375355–13.828750 seconds,
mean 4.465721 seconds, median 2.752664 seconds. The original and final runs
and reviews remain preserved. `results.csv` was generated from the final run.

This is agent self-review on known official questions after generic tuning,
not an independent assessor grade or held-out generalization estimate. See
`EVALUATION.md` for the per-question review and reproduction procedure.
Five evaluation tests cover exact CSV output, review/run hash binding, grading
flag consistency, technical-failure handling and the fifteen supplied inputs.

## Stage 09: isolated installation and final local release

A separate source copy and brand-new Python 3.12.3 virtual environment were
created outside the workspace, with no system site packages. All 72 pinned
requirements installed from a separate cached wheelhouse using --no-index.
This reuses downloaded wheel bytes, not installed packages; external indexes
were not contacted again. The fresh process imported Torch/NumPy from its own
venv and the application from its separate source copy.

The fresh suite passed all 151 tests in 27.66 seconds, with no broken
requirements. All 72 installed versions matched. Runtime hashes matched the
final official evaluation exactly. Real offline MiniLM checks reproduced the
48×384 matrix and full top-9 development evidence coverage. Re-exporting the
final results reproduced results.csv byte-for-byte.

The fresh service started at port 8123 with an exported PORT override, ready
health returned 200, and a real Gemini request answered password length and
sharing correctly with exact citations in 7.405028 seconds. The original
question spaces were preserved. Fresh-model loading used the shared cache of
the pinned revision, not a fresh network model download. Test servers were
stopped after verification. See REPRODUCIBILITY_CHECK.json and repro_*.json.

`docs/SOURCE_MANIFEST.json` records hashes of all 17 unchanged source-pack
files and the pinned embedding revision. `scripts/release_check.py` scans
candidate source/report files, embedded DOCX text, Git configuration and all
locally stored blob/commit/tag objects, including unreachable objects, using
credential patterns and the configured key without printing values. It also
checks tracked secret/environment files and .env ignore rules. This is a
credential scan, not a guarantee against every possible secret format or a
dependency vulnerability audit. Detector tests passed; the final report is
SECURITY_CHECK.json. Local .env permissions are 0600.

The archive at dist/KestrelIQ-submission.zip is an allowlisted source snapshot
with runnable code, tests, docs, policies, evaluation evidence and results.csv.
It excludes .env, virtual environments, .git, model weights, caches and dist.
Its checksum is stored beside it. Archive integrity, required entries and
excluded paths are checked after creation. See FINAL_CHECK.md for release
scope, actual verification and remaining external actions.

No commit, push, deployment or assessment submission was performed. The Git
working tree is preserved with implementation changes still uncommitted.
