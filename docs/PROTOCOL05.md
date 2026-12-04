# v0.5.0 · Frozen continuity and state-boundary checks

Start from [v0.4.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf). Preserve earlier code pins and evidence, including the 32-node v0.3 HOLD. No changes to the frozen model, bank, reader, gain, routing or structural stop decision. No fitting, gain sweep, data-dependent retries or additional Qwen smoke. No live storage of prompts, labels, output traces or experimental donors. The CLI accepts explicit commands only. It may report observed agreement without declaring that a token is correct.

## Locked panel

Two independently initialized synthetic streams, two keys each, one relation (`color`). Names and values are distinct from the v0.4 panel. [Scoring IDs](../tools/panel05.py) come only from GGUF tokenizer metadata. Use fixed order with no stochastic sampling. Each stream supplies four reads in order (initial binding, second binding, corrected first, retained second). Alternate `/ask What color is KEY?` and `/ask What is KEY's color?` by parity of the zero-based group and read indices. No target text or candidate mask is provided to the inference call.

| Stream | First | Other | Correction | Unrelated next-token prompts with their targets |
|---|---|---|---|---|
| 0 | oak → tan tan | comet → lime! | purple; | The musician tuned the → guitar / The bus stopped at the → station |
| 1 | island → navy navy | lantern → rose... | coral! | A warm scarf kept out the → cold / A tiny seed grew into a → plant |

For each stream teach both, reset, reopen, reject a duplicate and an absent-key correction, and reject unrecognized, ambiguous and hidden-separator requests before admission. Use `/correct` then `/reload` and a new session. Require complete rollback of the corrected image. Test absent key, wrong relation, another stream's existing key and deletion followed by reload and a query. Reopen the same directory under the same stream name. Verify the sequence and state hashes across every operation. The [worker](../tools/smoke05.py) also runs fixed two-step unmarked conversational completions. Test unmarked questions and unverified correction statements separately with deterministic software fixtures.

## Controls and diagnostics

Compare every live answer against a second unrestricted forward through the v0.4 engine and reader imported from a trusted local checkout. Copy only its original package files after verification against the digest-pinned manifest. Load exactly the same numerical image. Share the frozen model, tokenizer and derived covariance factor. Compare tokens, text, step traces, structural stops and displacement hashes. Also report historical raw, B_gate and untouched four-step prefix controls, using the same comparison rules as v0.4.

Report syntax versus address failure, admission, numerical retrieval, native output, stopping and ordinary fallback. At each emitted position record the frozen head's bank-only winner separately from the actual native winner. The diagnostic is evaluated after native argmax and the stopping decision. Compare both with the target offline. A wrong bank-only winner is a failure of this diagnostic readout. A correct bank-only winner followed by the wrong native answer localizes an expression disagreement. No probe proves irreversible loss. Include all failures and distinguish these from unsupported requests.

## Numerical and preservation checks

Use the unchanged [v0.4 precision policy](PROTOCOL04.md). Check the signed loss identity and independent reference KL to 1e−10 nats. Both 64- and 128-node variance integrals must match direct KL and each other to 1e−7 absolute. Verify the original 40 archived comparisons and all 16 fresh comparisons, including the PyTorch summaries to 1e−9. Reproduce the original six first-position unassisted and forced distributions with the archived donor and residual bytes through the actual frozen head, tolerance 0.001. No new historical backbone inference. Keep the fixed-donor test and 0.25-nat ceiling.

For each fresh prose prompt compare automatic next-token prediction against untouched Qwen. Force the actual paired initial or other first-position donor, unchanged, and separately the two second-position donors for the same binding before and after correction. Use identical prompt residuals, with no gating or recipient-specific rescaling. Measure applied displacement norms, source hashes and full output distributions. Report per-context NLL, excess, KL and target terms and equally weighted means with all four ordered two-context resamples for descriptive 95% endpoints. Tokens, prompts and repeated reads add no contexts. Neither fallback nor a smaller mean on a different panel establishes forced preservation.

## Resource and decision limits

Run software regressions, the numerical oracle, prior replay and all 14 offline Bug2Eval pairs first. Then one deterministic local Qwen worker with eight threads, seed-201 comparator, 600 seconds wall including startup, a 590-second cooperative deadline and 48 GiB sampled worker-tree RSS ceiling. Independent replay is CPU-only on saved receipts. Retain partial evidence if the worker fails.

Functional release requires all eight unrestricted exact reads, eight correct stops and eight v0.4 matches, both corrections, both retained bindings, all eight abstentions, all admission, rollback, reload and isolation checks, valid stage records, no ordinary activation, unchanged winners with ≤0.001 maximum logit discrepancy, and both reset histories passing. Require numerical verification, fixed-donor identity, full test suite, sensitive-data audit and clean-clone installation and replay. No requirement that the bank-only diagnostic outperform native generation. Retain the original independent scientific gate of an upper paired 95% loss endpoint ≤0.25 nats in every original forced stratum and all other prior criteria. Scientific qualification remains HOLD. Human review is required before further cycles or deployment.
