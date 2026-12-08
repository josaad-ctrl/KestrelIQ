# KestrelIQ: failures, improvements and limitations

Company Policy Q&A Assistant | Learn2Earn practical assessment | 8 December 2026

## Approach and verification

KestrelIQ answers employee questions using only ten supplied fictional company
policies. It exposes a FastAPI service with `/health` and `/ask`. The corpus is
split into 48 numbered sections. A pinned CPU MiniLM model produces normalized
384-dimensional embeddings; NumPy cosine search retrieves nine sections.
Gemini 3.5 Flash-Lite generates a structured answer from their evidence.

Retrieved paragraphs and bullets retain exact source spans. The model selects
evidence IDs, and Python constructs and validates the quotations. Unsupported
questions receive a refusal with no citations. Provider or application failures
return HTTP 500 rather than masquerading as policy refusals.

Verification included 151 passing automated tests in a separate source copy and
fresh virtual environment, real embedding/retrieval checks, live Gemini grounding
tests, and actual HTTP requests. The tests cover input boundaries, exact question
echo, citation tampering, numerical thresholds, cancellation and technical errors.
The isolated installation reused cached dependency wheels and model weights;
completely fresh network downloads on another machine were not repeated.

## Where the assistant failed and what changed

**Retrieval missed part of a multi-document question.** In independent development
checks, retrieving three or six sections found 19 of 20 required evidence
occurrences. A question combining study leave and software installation needed a
software rule ranked eighth. Increasing top-k to nine recovered all required
evidence for the 16 supported development questions, including four cross-document
questions. This broader context improves measured recall but adds irrelevant text
and does not guarantee coverage of every future question.

**Initial answers were incomplete.** The first official-question run had ten
correct answers, three correct refusals and two partially correct answers under
strict source-based review. The gift answer correctly required declaration and a
Compliance decision but omitted the absolute cash, voucher and gift-card ban.
The resignation answer gave the correct 50% repayment rule without calculating
the requested NGN 150,000. General prompt instructions were strengthened to
include applicable prohibitions and calculate requested amounts with units.
No question-specific answers or routing rules were added.

**Provider errors affected reliability.** A complex response schema caused Gemini
validation errors. The provider-facing schema was simplified while retaining
strict local validation and allowed evidence IDs. Observed 503 and connection
failures led to one bounded retry after 0.5 seconds. Both provider attempts share
a 35-second generation deadline within the default 45-second request budget.
Authentication, quota and validation errors are not retried.

## Evaluation outcome and its interpretation

All 15 official questions were run again through the real HTTP endpoint. The final
source-reviewed result was **12 correct answers, three correct refusals and zero
failures**. Every response returned HTTP 200. Endpoint latency ranged from
**1.375 to 13.829 seconds**, averaging **4.466 seconds**, below the 60-second limit.
All 24 citation objects matched their original policy sections.

Raw responses, both reviews and the initial failures are retained. Because the
official questions informed prompt improvements, the final score is a regression
result on known questions, not an independent assessor grade or a held-out
generalization estimate. Automated shape and source checks were followed by
agent review of the claims against the policies.

## Known limitations

**Exact citations do not prove semantic support.** Source-span checks establish
where a quotation came from, but a model may still make an unsupported inference
or omit a condition. There is no separate runtime entailment verifier. Conservative
instructions and the successful grounding cases reduce risk without eliminating it.

**Retrieval and refusals remain imperfect.** Similarity measures relevance rather
than confidence or answerability. Unsupported questions can retrieve plausible
sections, and multi-part questions may need evidence outside the top nine. The
current conservative policy refuses an entire question when an essential part is
unsupported, which can withhold a useful answer to its supported portion.

**External services and operating conditions matter.** Gemini requires connectivity
and available quota. One retry cannot guarantee recovery. First-time installation
needs package and model downloads. The supplied Markdown parser assumes the
assessment's simple format; oversized corpus sections are rejected rather than
automatically subdivided. Sustained concurrency and production load have not been
benchmarked. Timed-out CPU work cannot be forcibly stopped, although its late
result is discarded.

## What should improve next

1. Build a genuinely unseen test set with paraphrases, ambiguous eligibility,
   unsupported subquestions, numerical boundaries and new policy combinations.
   Obtain independent semantic review and track retrieval recall separately from
   answer correctness and refusal quality.
2. Investigate generic multi-part query decomposition or evidence expansion for
   retrieval misses. Compare any improvement against the current latency and
   context-size baseline rather than adding question-specific exceptions.
3. Evaluate a bounded claim-support check and broader adversarial tests. Measure
   false refusals, unsupported claims and added latency before adopting it.
4. Verify installation with empty caches on another machine and test concurrent
   requests. If publicly deployed, add authentication, rate limiting, HTTPS and
   operational monitoring; hosted deployment is outside the assessment scope.

## Supporting evidence

`results.csv`; `docs/EVALUATION.md`; `evaluation/official_run_final.json`;
`evaluation/official_review.json`; `docs/REPRODUCIBILITY_CHECK.json`.
