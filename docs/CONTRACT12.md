# ENDOGEN preservation and failure contract

This document specifies the v0.11 research application examined on the v0.12 review branch. It adds no serving logic. The [state recovery procedure](STATE11.md), [supported grammar](GRAMMAR11.md) and [readiness decision](READINESS11.md) still apply.

## Who sees what

| Stage | Available observation | Required behavior and limit |
|---|---|---|
| [Consent and routing](../endogen/routing11.py) | Validated current line, explicit command and session scope | Reject invalid input. A definite supported instruction can authorize a change. Clarification queues nothing. Slash commands still work outside opt-in. A lexical rule cannot establish a user's true intent. |
| [Relevance and attribution](../endogen/console.py) | Current wording and translated command, plus an optional task label | Use a single canonical binding. Attribute a saved answer to the user. The display label stays outside token selection. Chat and raw completion bypass retrieval. |
| [Address and admission](../endogen/state.py) | Current key, relation, ordinal and active numerical state | Check tag, exact numerical address, quarantine status, membership and confidence. No approximate match on a miss. An ambiguous collision can persist defensive quarantine metadata. Do not promise every rejected write leaves all file bytes unchanged. |
| [Validation](../endogen/lifecycle10.py) | One disposable binding snapshot with all ordinals, solve status, finite vectors and positive confidence | Withhold an invalid or incomplete binding. A missing fact abstains. Buffer output and observation callbacks until the complete response validates. Consistency does not establish the truth of the assertion. |
| [Reader](../endogen/reader.py) | Reset residual from canonical query and generated prefix, retrieved direction, active flag and frozen model geometry | Apply the existing bounded policy. No gold answer, historical text, assessment target or teacher-forced prefix. The bank-only top token is a recorded diagnostic. |
| [Native generation](../endogen/engine.py) | Frozen final normalization and head applied to the intervened residual | Unrestricted vocabulary argmax. Advance from actual emitted tokens. Structural stopping uses next-ordinal validity and the length cap. Stop correctness and content correctness are separate. |
| [Recovery](../endogen/persistence.py) | Profile-bound envelope and expected current bytes, one optional predecessor | Compare under lock. The application validates the predecessor before rollback. Forget removes its binding and the entire undo snapshot. Restart clears scope. Numerical representations are not encryption. Logical deletion is not guaranteed secure erasure. |
| [Offline lab](../tools/smoke11.py) | Matched prefixes, registered target, donor displacement, recipient and two head outputs | Force the actual saved displacement on an unrelated recipient after generation. The live relevance decision is deliberately absent here. These labels and directions never become an inference policy. |

## Failure containment and reporting

1. **Ordinary bypass.** Require zero applied memory displacement and compare template, prefix, unrestricted tokens, stops, display and logits against untouched Qwen on the same input. Keep the registered absolute logit tolerance of 0.001. Quality of the ordinary answer is a separate observation.
2. **Authorized use.** Check relevance, numerical recovery, complete exact expression, attribution and termination separately. At each generated prefix compare the intervened head with the unmodified head on that same residual. This is a local conditional comparison. The unmodified model might have generated another prefix on its own.
3. **Accidental activation.** Record a false activation when an ineligible turn receives an actual nonzero displacement. Report its frequency among ineligible turns and its joint frequency among decisions. Measure conditional excess only on affected, labeled requests. If there are none, report it as unavailable. Never treat the absence of an event as evidence that it would be harmless.
4. **Forced exposure.** Keep the original six fixed transfers, fresh positions and cross-stream transfers separate. Require identifiable, nonzero additions to the recipient. For the registered independent groups retain the paired 95% upper endpoint at or below 0.25 nats. No silent gate closure, target replacement, gain adjustment or substitution of KL for target loss. A failed forced test blocks scientific qualification even with flawless bypass.
5. **Invalid evidence.** Reject missing, mismatched, nonfinite or corrupted receipts. A coupled cross-stream transfer is a diagnostic. It cannot supply an independent history. A missing donor is an unmeasured case. Never impute zero loss.

## Decision boundary

The application is suitable for supervised experiments with synthetic data, the pinned local environment and a private test directory. No change to a live decision, model weight, read strength, persistence format or authorization boundary follows from this audit. No external actions or continuous learning are authorized. A broader release needs representative histories, controlled storage fault testing and demonstrated preservation under genuine exposure. See the [mathematical audit](BOUNDARY12.md).
