# v0.7 · Bounded influence and practical usability

Base 3a40e61c663a7c4a624aa5cd594e4969bda869d5. The reference is the unchanged v0.6 bank, frozen Qwen, read policy, gain, revision and ordered stop. Only the marked console syntax and offline diagnostics change. No training, gain selection, clipping, alternative reader, oracle, inferred write or retuning. The published prior attempt was independently replayed before changes. All historical holds stand.

## Decision and budget before scoring

One local launch, CPU with eight threads, 600 wall seconds including startup, 590-second cooperative cutoff, AC required throughout, at least 32 GiB available to launch and 48 GiB peak sampled process-tree RSS ceiling. Use the v0.6 supervisor, rolling receipt and exclusive directory. A clock gap above five seconds or skew above two seconds, a timeout, a missing case or a repeated score blocks release. Do not replace, resume or retry. Use offline tests, the prior receipts and header-only tokenization first.

## Frozen cases

[Schedule](../tools/panel07.py) interleaves two fresh independent streams. Each holds one synthetic binding, reset before reading, one authorized replacement, and deletion followed by reload. Confirm both streams contain records before cross-stream queries. Use two histories to verify fresh context with the inherited 0.001 checks. No historical messages enter inference.

| Stream | First | Replacement | Prose and observed target | Related chat | Unrelated chat |
|---|---|---|---|---|---|
| grass | gold gold (6414,6414) | violet! (76990,0) | She poured tea into the → cup (10212) | What color is grass? One word. | Name one month. |
| snow | blue blue (6105,6105) | orange... (18016,1076) | He opened the old → book (2236) | In one word, what color is snow? | Give one weekday. |

Two different explicit paraphrases alternate across initial and revised reads. Require four accepted retrievals, four exact unrestricted sequences with correct stops, two revisions, both cross-stream and both post-delete abstentions. Require all four ambiguous or incomplete requests to stop before address lookup with useful clarification. Require no unintended change to state, 515,684 numerical bytes, 515,765 current-only and 1,031,449 with undo. Compare the diagnostic bank winner to target independently of native expression. A disagreement is descriptive. A successful solve alone cannot establish correctness.

## Ordinary use and forced exposure

For each chat, exercise the actual console dispatch, template, greedy prefix, display decoding and stopping. Use the full 16-step supported cap or an earlier generated end marker. Report truncation explicitly. An independent control renders the pinned GGUF template with one user, no tools and thinking disabled. Run untouched Qwen separately on its own generated prefix. Verify every actual prefix, nonempty token sequence, displayed text, stop reason, no bank activation, zero applied displacement, identical winners and maximum absolute logit error ≤0.001 on every step. Treat both prompts in a stream as paired observations. No gold chat answer or quality score. Check one unmarked prose step per stream against independent untouched logits.

Keep the original genuine fixed-donor test and 0.25-nat upper-endpoint ceiling. Verify historical evidence offline without rescoring cases. In each fresh stream transplant the exact initial first, initial second and revised second displacement onto the same unrelated prompt residual without recipient-specific scaling, using the frozen head. Check hashes and nonzero applied norms. Record automatic and each forced stratum separately. Compute signed target loss, KL, target-specific term, range R and R²/8. Recheck all eligible distributions with the original 1e−10 identity and independent KL tolerances and 1e−7 absolute path integration tolerances (64 and 128 nodes and their difference). Bound violations above 1e−10 or disagreement in shared NLL/KL fields above 1e−10 block verification. Unlabeled chat has KL and range metrics only. No inference uses evaluation labels.

Report equally weighted stream means and descriptive 95% endpoints from four ordered two-stream bootstrap draws, i.e. extrema. Neither multiple tokens nor repeated reads add independent contexts. The scientific gate requires every forced upper endpoint ≤0.25 nats and all prior gates. Normal routing, small observed means and sufficient range tests cannot replace it. Publish only after functional, software, numerical, resource, privacy and clean-clone checks pass. Stop at human review.
