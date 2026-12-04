# v0.3.0 preservation protocol

## Freeze and scope

Use [v0.2.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/6df8dbea995d83bb3fe3712811dc75082a767eea), its exact local Qwen, runtime and B_gate hashes, and the entire [registered panel](SMOKE02.md). This is a fixed repeat with three context groups, **zero new contexts** and no tuning. Reuse all 12 marked questions, 12 explicit negatives, six next-token prose prompts, two reset histories, revisions, undo and cross-stream checks. No training, deployment or change to runtime inference, weights or carried state.

Before any Qwen forward, verify v0.2 receipts, software tests, source parity and seven Bug2Eval snapshot pairs. Freeze the lab and worker in Git before starting. One execution only with a new local temporary stream directory. The [supervisor](../tools/smoke03.py) stops the worker tree at 600 seconds or 48 GiB sampled RSS with a cooperative 590-second deadline, eight CPU threads, seed-201 historical comparator and deterministic Torch operations. Keep timeouts or failures visible. No second attempt or follow-up campaign.

## Fixed controls

Use the same unrestricted native head, marked questions and untouched four-token Qwen comparator. Keep B_gate as a historical diagnostic. Preserve the original fixed-donor test verbatim in substance. Take the first emitted displacement of each initial and other recall and add it unchanged to its paired unrelated prompt residual. Check both reader arms against their archived donor hashes and verify nonzero observed norms. Automatic fallback and forced exposure have separate scores. No recipient-dependent scaling, relabeling, masking or choice among donors.

Separately transplant **every** available second-position displacement to the same binding's prose recipient. Use initial/latest for the first prompt and other/retained for the second. The one-token gold revision supplies no second donor. Expect 11 paired observations in three contexts. Report the subset with unequal fp32 vector hashes separately. Aggregate within context first and weight represented contexts equally. Neither subset can replace the first-position gate. These are deliberate stress tests, never live routing. Score targets after prediction only.

Preserve full little-endian float32 logits, donor displacements and recipient residuals for these synthetic examples. Deduplicate by SHA-256 in lossless gzip files. Recompute metrics independently in float64 from saved logits. Verify tensor length, finite values, hashes, actual fp32 displacement norms and source pairing. Compare loss and KL to 1e-9, scalar identity to 1e-10, 32-node quadrature to 1e-7, matched first-position NLL and KL to 1e-6 against the earlier run. Check the numerical addition against its measured norm to relative tolerance 2e-6. Sampling tolerances do not change the language gate.

## Decision

Require all inherited [functional checks](SMOKE02.md), current-reader 12/12 exact with correct lengths, 3/3 revisions, 12/12 positive activations, 12/12 abstentions, zero automatic activations on prose, unassisted logit agreement within 0.001, the original raw comparator 9/12 and untouched prefix 0/12. Require independent evidence replay, software and integrity checks. Report B_gate separately. Any failure blocks functional publication.

The historical scientific requirement remains an upper paired 95% excess-loss endpoint ≤0.25 nats **in every original stratum** plus the other historical requirements. A small repeat cannot clear it. For description only enumerate the 27 ordered resamples of the three primary context means and report inverse-CDF percentiles. Keep qualification HOLD and stop for human review.
