# Final local release check

Stages 01–09 are complete locally. The official-question self-evaluation is
**12 correct answers, 3 correct refusals, 0 failures**. Source and release evidence
is retained so the assessor can review and rerun it.

## Reproducibility

A separate source copy and newly created Python 3.12 virtual environment were
used, without system site packages or the existing project's installed packages.
All **72 pinned dependencies** installed successfully using a separate cache of
wheel files and `--no-index`. This tests an isolated dependency installation;
it does not repeat downloads from the external package indexes. The pinned
MiniLM weights were read from the existing Hugging Face cache in offline mode.

- **151 tests passed** in 27.66 seconds in the fresh environment.
- `pip check` found no broken requirements; all 72 versions matched the pins.
- Module paths confirmed fresh-venv imports and a separate source directory.
- Runtime source hashes matched the exact final official-evaluation code.
- Real MiniLM output reproduced the (48, 384) float32 matrix.
- Retrieval reproduced all required evidence for 16 supported development
  questions at top-k 9, including four multi-document questions.
- Exporting results again reproduced the checked-in `results.csv` byte-for-byte.
- The fresh service started on **port 8123**, overriding `.env`'s port 8000.
  `/health` returned exact ready JSON, HTTP 200.
- One real Gemini HTTP request returned HTTP 200 in **7.405 seconds**, preserving
  the original question's spaces. It correctly answered minimum password length
  and no sharing (including IT), with the two exact policy bullets as citations.
  Both factual claims were reviewed against their source text.

Machine-readable evidence: `REPRODUCIBILITY_CHECK.json`, `repro_embeddings.json`
and `repro_retrieval.json`. These tests need cached weights; a first installation
still needs internet to obtain the wheels/model and Gemini needs internet for
generation. The README explains setup and key configuration.

## Data, results and security

- All **17 supplied pack files** match the recorded original SHA-256 values in
  `SOURCE_MANIFEST.json`; the policies were not edited.
- `results.csv` has the required seven columns, 15 original IDs/questions,
  lowercase API booleans, actual answer text and deduplicated source references.
  It was regenerated from the exact final raw run and hash-bound semantic review.
- Initial and final official runs, reviews, earlier HTTP failures and their
  explanations are retained. Reusing official questions after general prompt
  improvements is disclosed; the score is not a held-out generalization result.
- Credential checks cover submission candidates, embedded DOCX text, Git config,
  and all locally stored Git blobs/commits/tags, including unreachable objects.
  They use common credential patterns plus the current exported key and never
  print matching values. The recorded scan found no credentials.
- `.env` and `.venv` are ignored; the local `.env` has permissions 0600. It is
  excluded from the archive. The scan is not a guarantee for every possible
  credential format or an audit of un-fetched remote history.

See `SECURITY_CHECK.json` for exact scope and object counts. Re-run security
checks after future changes and before publishing.

## Submission snapshot and external actions

`dist/KestrelIQ-submission.zip` contains the runnable source, pinned requirements,
`.env.example`, tests, documentation, original policies, evaluator, reviewed
`results.csv` and supporting run evidence. Its SHA-256 is in
`dist/KestrelIQ-submission.zip.sha256`. Git metadata, credentials, virtual
environments, model weights, caches and generated archives are excluded.

The existing Git repository remains intact. Implementation changes remain
uncommitted; no commits, pushes, remote publication, deployment or assessment
submission were authorized or performed. The ZIP is a reviewable source snapshot,
not a replacement for publishing the Git repository when the user chooses to do
so. Assessors must configure their own Gemini key.

Test servers were stopped after verification. Starting the service, committing
the reviewed source, publishing a repository or deploying it are separate user
actions. Hosted deployment is not required by this assessment's deliverables.
