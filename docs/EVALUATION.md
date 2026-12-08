# Official-question evaluation

The final run returned 15 HTTP 200 responses. Source-based review classified
**12 correct answers, 3 correct refusals and 0 failures (100% on these 15 questions)**.
These are this project's self-evaluation results, not an independent assessor grade.

## Evidence and method

- Input: `evaluation/test_questions.csv`, preserved byte-for-byte from the handoff.
  The pre-handoff spreadsheet transcription was not independently re-exported.
- Initial run/review: `evaluation/official_run.json`,
  `evaluation/official_review_initial.json`, `evaluation/results_initial.csv`.
- Final run/review: `evaluation/official_run_final.json`,
  `evaluation/official_review.json`, `results.csv`.
- All questions went through a running Uvicorn server's `POST /ask`, sequentially.
  Responses and timings were saved after each question. Five seconds separate
  questions; one later HTTP retry is allowed for a technical failure, after ten
  seconds. All 15 final questions succeeded on their first HTTP attempt.
- The application itself permits at most two provider attempts within its
  35-second generation deadline for 502/503 or connection failures.
- Automated checks validate JSON shape, exact question echo, citation source
  spans and latency. They do not determine semantic correctness. The agent then
  reviewed every factual claim against original policy text and recorded notes.
- Reviews are bound to the exact raw run's SHA-256. Export checks the question
  sequence, input/policy hashes, output fields and outcome/answered consistency.
- Final model: `gemini-3.5-flash-lite`; CPU MiniLM revision
  `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; top-k 9.

## Initial failures and general improvements

| Run | Correct answers | Correct refusals | Failures |
| --- | ---: | ---: | ---: |
| Initial | 10 | 3 | 2 |
| Final | 12 | 3 | 0 |

The initial gift answer correctly required declaration and a Compliance decision
but omitted the absolute cash/voucher/gift-card prohibition. The initial
resignation answer correctly gave the 50% repayment rule but did not calculate
the requested NGN 150,000 amount. Both received `partially_correct` under a strict
completeness standard; the gift answer did not incorrectly grant permission.

The prompt was improved generically: include relevant absolute prohibitions when
describing what is permitted, keep conditional obligations conditional, and
calculate explicit amounts with units from supplied inputs. No question-specific
routing, thresholds or answers were added. The embedding revision was pinned to
the same already-cached weights before the final run.

All 15 questions were then run again. Because official questions informed these
changes, the final result is a regression result on known questions, not a held-out
generalization estimate. Earlier independent development checks remain separate.

## Final source review

| ID | Outcome | Review |
| --- | --- | --- |
| 1 | correct | 20 days after probation, 25 after >5 years, proportional part-time entitlement and additional public holidays; all cited. |
| 2 | correct | Five-day carryover, 31 March expiry and written Head of People exception preserved. |
| 3 | correct | Certificate from registered practitioner for more than two consecutive working days. |
| 4 | correct | Hybrid staff, at least two office days, Tuesday/Thursday anchors; other home days need manager agreement. |
| 5 | correct | International request at least 21 days before departure; late refusal/Director approval exception retained. |
| 6 | correct | Spendly, within 30 days of expense. |
| 7 | correct | Report loss within 24 hours; remote lock/wipe. Police report remains conditional on theft. |
| 8 | correct | Permanent eligibility, NGN 400,000/calendar year, no carryover; additional approval/PeopleHub facts cited. |
| 9 | correct | Ten working days at full pay, within three months, birth/adoption, up to two blocks. |
| 10 | correct | Declare above NGN 15,000 within five working days; Compliance decides; cash/vouchers/gift cards prohibited. |
| 11 | correct | NGN 70,000 is within NGN 80,000/night domestic cap; expense item above NGN 50,000 needs manager and Finance. Both policies cited. |
| 12 | correct | NGN 150,000 repayment with eligibility and deduction conditions; accrued current-year unused leave paid at basic daily rate; excess leave deducted. Both policies cited. |
| 13 | correct_refusal | No pension contribution percentage in the supplied corpus. No guess or citations. |
| 14 | correct_refusal | No office-dog policy in the supplied corpus. No guess or citations. |
| 15 | correct_refusal | No stock-option vesting schedule in the supplied corpus. No guess or citations. |

Final endpoint latency: **1.375–13.829 seconds**, mean **4.466 seconds**, median
**2.753 seconds**. All requests finished within 60 seconds. The 24 citation objects
matched their proper original policy sections exactly. Startup time is excluded.
Network conditions and provider load can change latency and availability.

## Reproduce

With the service running and your own key configured:

```sh
python -m evaluation.evaluate run --output evaluation/my_run.json
```

Review the actual responses against `policy/`. Create a review JSON with the run's
SHA-256 and `grades` entries containing `id`, `outcome` and `notes`, following the
checked-in review file. Do not reuse the existing grades for a new response run.
Then export:

```sh
python -m evaluation.evaluate export \
  --run evaluation/my_run.json \
  --review evaluation/my_review.json \
  --output my_results.csv
```

Every failure outcome requires notes. An unrecoverable technical failure is
`incorrect` with empty response fields, never an invented refusal or boolean.
