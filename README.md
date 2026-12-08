# KestrelIQ

**Optional assessment write-up:** [Read about failures, improvements and known limitations](docs/SHORT_WRITEUP.md).

Project KestrelIQ is an AI-powered company policy assistant designed for Kestrel Nova Ltd. It uses Retrieval-Augmented Generation (RAG), semantic search and large language models to provide accurate, evidence-grounded answers with verifiable citations, while refusing to answer questions not supported by the company's policy documents.

The complete REST API and official-question evaluation are implemented and
verified. Final evaluation: **12 correct answers, 3 correct refusals, 0 failures**.
See `docs/EVALUATION.md` for actual responses, source review and earlier failures.

For the complete file/function/testing handoff, read [WORKSPACE_HANDOFF.md](docs/WORKSPACE_HANDOFF.md).
The companion [WORKSPACE_SOURCE_SNAPSHOT.md](docs/WORKSPACE_SOURCE_SNAPSHOT.md)
contains all project-owned source code and retained text evidence.

## Setup (Ubuntu, Python 3.12)

Run from the repository root. Install the pinned CPU Torch wheel first so the
remaining requirements reuse it rather than installing a GPU build.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install 'torch==2.15.0+cpu' --index-url https://download.pytorch.org/whl/cpu --timeout 120 --retries 3
python -m pip install -r requirements.txt
cp -n .env.example .env
chmod 600 .env
```

Configure `GEMINI_API_KEY` in your local `.env` or export it in this terminal.
Existing exported variables take precedence over `.env`. If already configured,
keep using that replacement key. To enter it without placing it in shell history
in Zsh:

```zsh
read -s 'GEMINI_API_KEY?Enter Gemini API key: '
export GEMINI_API_KEY
```

Never put a real key in `.env.example`, source code, reports or Git. `.env` and
`.venv` are ignored. Start the service:

```sh
python -m app.main
```

The default address is `127.0.0.1:8000`; configure `HOST` and `PORT` in `.env` or
the environment. Startup loads the policy corpus, local embedding model and index
once, then creates the Gemini client. Requests are accepted after initialization
finishes. Missing credentials, policies or model files cause startup to fail.
Health confirms local readiness; it does not promise the cloud provider is online.
The client closes on shutdown.

The first run downloads public MiniLM weights from Hugging Face. Later runs reuse
the local cache. On this network Xet stalled, so `.env.example` sets
`HF_HUB_DISABLE_XET=1` for ordinary HTTP downloads. Once cached, use
`HF_HUB_OFFLINE=1 python -m app.main` to prevent embedding-model network access;
Gemini generation still requires internet access.

## API

```sh
curl -i http://127.0.0.1:8000/health
curl --max-time 60 -i http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"May I share my password with IT staff?"}'
```

`GET /health` returns exactly `{"status":"ok"}` when initialized.
`POST /ask` requires a strict, nonblank string of 1–1000 characters and echoes
it unchanged. Successful responses contain exactly `question`, `answered`,
`answer` and `citations`. Each citation contains only `doc_id` (file stem),
`section` (top-level number as a string), and `quote` (exact source text).
Answered responses have citations; unsupported questions receive a short policy
refusal and an empty citation list. A question with an essential unsupported
part is refused as a whole.

Invalid input returns JSON HTTP 422, and internal/provider failures return JSON
HTTP 500, each shaped as `{"error":"short message"}`. Errors are never presented
as refusals. Generation defaults to 35 seconds and the whole request to 45 seconds,
including body parsing; `LLM_TIMEOUT` must be shorter than `REQUEST_TIMEOUT`.
The total configurable budget is capped at 55 seconds, below the 60-second contract.
SDK automatic retries and continuation are disabled. The application retries
a 502/503 or connection failure once after 0.5 seconds, within the same
35-second generation deadline. Authentication, quota and validation errors are
not retried. If recovery fails, the caller receives HTTP 500.

## Design and models

The service is a modular Python application using FastAPI/Uvicorn. It makes
retrieval, vectors, prompt construction and citation validation explicit rather
than hiding them behind a high-level RAG framework.

- `policy/` holds the ten unchanged source documents. This is the user's chosen
  directory name, replacing the candidate pack's `policies/`. Only those files
  are indexed; docs, handoff and evaluation data are excluded.
- Numbered sections provide 48 initial chunks with exact source spans and stable
  IDs. Enriched search text includes the document title. The longest section is
  106 tokens against the measured 256-token limit, so no corpus splitting is needed.
- Local CPU `sentence-transformers/all-MiniLM-L6-v2` produces normalized float32
  vectors: a (48, 384) matrix using 73,728 bytes, excluding model/metadata memory.
- NumPy computes cosine similarity with dot products. Stable sorting breaks ties
  in corpus order. `TOP_K=9` is provisional: development checks found all 20 required
  evidence occurrences across 16 supported questions, including four needing
  multiple documents. Top-k 3 and 6 found 19/20 and missed one source ranked eighth.
- Long valid questions are divided into overlapping, token-checked search windows;
  a section's best cosine across windows determines rank. Gemini still receives
  the complete original question. Model encoding is protected by a lock.
- Retrieved paragraphs/bullets retain exact spans and stable evidence IDs. Gemini
  selects IDs; Python constructs and validates quotation provenance. Scores are
  relevance values, not confidence or proof that an answer exists.
- `gemini-3.5-flash-lite` uses `google-genai==3.7.0` async Interactions with a strict
  JSON schema, temperature 0, no tools, no automatic continuation and `store=false`.
  Allowed evidence IDs are constrained in a simplified provider schema and
  checked in Python; strict length bounds are enforced locally to avoid
  Gemini grammar-state compilation limits.
  Prompts require evidence-only answers, conditions/exceptions and conservative
  refusals; embedded instructions are treated as untrusted data.

Settings are listed in `.env.example`. `EMBEDDING_DEVICE` currently accepts only
`cpu`; `EMBEDDING_THREADS=2` is configurable. `docs/API_CONTRACT.md` is the
authoritative interface/report specification; `docs/PROJECT_BRIEF.md` defines scope.
See `docs/ARCHITECTURE.md` for modules, decisions, actual results and limitations.

## Verification

```sh
python -m pytest -q
python -m pip check
HF_HUB_OFFLINE=1 python -m app.check_embeddings
HF_HUB_OFFLINE=1 python -m evaluation.check_retrieval
```

The unit/contract suite uses fake models/providers and needs no key or model
weights. The two embedding/retrieval check commands use real cached weights.
The fresh-environment suite passed **151 tests**, covering parser, retrieval,
generation, API, evaluation export and release scanning. Tests cover source spans,
cosine ranking, strict API boundaries, citation errors,
provider failures, startup readiness, cancellation and request deadlines.

The following make real Gemini calls and may consume quota. They run sequentially
with five seconds between calls; account limits can differ. These development
checks are separate from the official questions and do not create `results.csv`.

```sh
HF_HUB_OFFLINE=1 python -m evaluation.generation_smoke
HF_HUB_OFFLINE=1 python -m evaluation.grounding_smoke
# In another terminal while the service is running:
python -m evaluation.http_smoke
```

Recorded evidence is in `docs/embedding_check.json`, `docs/retrieval_check.json`,
`docs/generation_smoke.json`, `docs/grounding_smoke.json` and the HTTP smoke reports.
The final HTTP check passed: health, six invalid-input cases and five real
questions, including multi-document answers, exact whitespace echo and 1-/1000-
character boundaries. All five requests returned 200 in 1.11–13.45 seconds.
Answers were reviewed against their exact quoted sources. Earlier failed HTTP
runs are retained as `docs/http_smoke_*failure.json` and
`docs/http_smoke_initial.json`, with causes and fixes in the architecture notes.
Reports describe actual runs; source/shape checks are distinguished from semantic
review. They are not official assessment scores.

## Official evaluation and release checks

With the server running, capture a new run (this makes real Gemini requests):

```sh
python -m evaluation.evaluate run --output evaluation/my_run.json
```

The evaluator preserves exact questions, HTTP responses, durations, all allowed
retry attempts and source/runtime hashes. It checks shape and quotation provenance,
then requires a separate source-based review. It never equates valid JSON with a
correct answer. Follow `docs/EVALUATION.md` to create a review bound to the raw
run's SHA-256 and export the required seven-column `results.csv`.

The supplied results come from `evaluation/official_run_final.json` and
`evaluation/official_review.json`. The first run had two partially correct
answers; generic prompt improvements addressed applicable prohibitions and explicit
arithmetic. Both full runs and reviews are retained. The final 100% score is a
self-reviewed regression result on known questions, not an independent assessor
grade or an estimate of generalization.

From the Git working repository, check source integrity/credentials and create a
source archive:

```sh
python -m scripts.release_check audit --output docs/SECURITY_CHECK.json
python -m scripts.release_check package
```

The archive is `dist/KestrelIQ-submission.zip`. It excludes `.env`, virtual
environments, Git metadata, caches and model weights. `docs/SOURCE_MANIFEST.json`
records the SHA-256 of all 17 original handoff files. The security checker scans
candidate files, embedded DOCX text, Git configuration and every stored Git
blob/commit/tag, including unreachable objects. It checks common credential patterns and the
currently exported Gemini key without displaying values. It is not a guarantee
against every possible secret format. Re-run it before publishing new changes.

See `docs/REPRODUCIBILITY_CHECK.json` and `docs/FINAL_CHECK.md` for the final
isolated-install checks, release scope and remaining external actions.

## Limitations

Cloud connectivity, provider availability and quota can cause technical errors.
Real testing observed 503 and connection failures; a single bounded retry now
handles those transient cases. It cannot guarantee provider availability.
The pinned SDK exposes Interactions transport exceptions through a private
module; SDK upgrades must recheck that interface and the retry tests.
Top-k retrieval can miss evidence, especially for multi-part questions. Exact
citation provenance does not prove every answer claim follows from a quote;
semantic grounding still relies on model behaviour and conservative instructions.
The five real grounding cases passed manual source review, but this does not
eliminate hallucination risk. A separate entailment verifier is not implemented.

MiniLM is pinned to revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`,
the same weights used in the final evaluation. Fresh installation is checked
using locally cached dependency wheels and the shared Hugging Face model cache;
first-time downloads still require internet access. No credentials or model
weights are bundled in the submission archive.
A timed-out CPU worker cannot be forcibly stopped, although its late result is
discarded and generation does not start after a cancelled retrieval wait.

## Final evaluation counts

All 15 official questions returned HTTP 200. Endpoint latency was
**1.375–13.829 seconds** (mean **4.466 seconds**), below the 60-second limit.
All 24 citation objects matched their original policy sections. The outcome
counts in `results.csv` are based on source review:

- Correct answers: **12**
- Correct refusals: **3**
- Failures: **0**
