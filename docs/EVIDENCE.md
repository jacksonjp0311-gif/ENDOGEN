# Engineering evidence ledger · v0.11.0

## v0.11.0 · Engineering PASS · Scientific HOLD · v1.0 NO-GO

[Protocol](PROTOCOL11.md) · [Parser design](PARSER11.md) · [Native trace](../evidence/v0.11.0/trace.jsonl) · [Vectors](../evidence/v0.11.0/vectors) · [Recount](../evidence/v0.11.0/summary.json) · [Supervisor](../evidence/v0.11.0/resource.json) · [Readiness](READINESS11.md)

### Parser only

The [frozen inputs](../evidence/parser11/parser_cases.jsonl) and [predictions](../evidence/parser11/predictions.jsonl) agree on **60/60 complete histories and 1,380/1,380 turns**. Each history uses two symbolic streams. We observed 480 hits, 120 misses, 240 new records, 60 duplicate rejections, 60 replacements, 60 deletions, 60 clarification requests, 60 chat decisions and 240 scope changes. No unintended symbolic changes occurred. [Raw counts and hashes](../evidence/parser11/summary.json).

These authored histories share phrase families. They do not test the tokenizer, numerical state or native output. Under hypothetical independent representative sampling, zero failures in 60 histories gives a one-sided 95% upper failure rate of 4.8703%. The analogous figure for three is 63.1597%. Neither sample establishes a population rate.

### Native Qwen · three fresh histories

One supervised run covered 78 turns. The first process exited before a new interpreter opened three distinct saved envelopes. File and payload digests matched across the handoff. Scope started off each time. The two prior-text reset checks met the registered tolerance. Table entries are the actual generated strings in test order.

| History | Initial → revised → contextual → retained → sibling after deletion |
|---|---|
| Meal and cloud | soup → fresh bread → fresh bread → garden → yellow |
| Stone and tea | school → concert hall → concert hall → mint → jane |
| Movie and sun | cars → star wars → star wars → studio → ben |

All 15 unrestricted sequences were exact, structurally stopped and correctly attributed, including six direct and nine contextual answers. The bank-only head had 21/21 correct winners. The native head had 21/21. All three revised v0.10 controls independently generated the same six tokens, prefixes and displacements. Each duplicate teach was rejected. The v0.10 translator would submit all three hedged replacements. The new guard requested clarification in all three. The old proposed edits were never executed.

Among the 30 registered decisions there were 15 true uses, 15 true non-uses and no false positives or negatives. Precision and recall were 1. All three ambiguous questions requested clarification. Three cross-stream and three post-deletion misses abstained. Each of these rates was identical in all three histories. Their descriptive intervals collapse to the observed rates. The 78 turns are dependent within histories.

### Preservation

The following means use equal history weights. Loss and KL are in nats. Range is measured on the actual logit displacement. The last column reports the descriptive paired 95% interval for excess loss. Independent resampling units are histories, with all 27 ordered draws for three histories. Different panels cannot identify a change in the reader.

| Exposure | Base NLL | Changed NLL | Excess | KL | Mean R | Excess interval |
|---|---:|---:|---:|---:|---:|---|
| Ordinary prose | 1.2571 | 1.2571 | +0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] |
| Authorized values | 8.7205 | 0.9295 | -7.7910 | 1.1374 | 10.0396 | [-8.3545, -7.3395] |
| Historical fixed donors | 3.0353 | 5.3818 | +2.3465 | 2.1563 | 11.5048 | [0.8783, 4.2428] |
| Fresh first position | 1.2571 | 1.7331 | +0.4760 | 0.3808 | 11.2978 | [0.1813, 0.6273] |
| Fresh second position | 1.2571 | 1.4229 | +0.1657 | 0.1367 | 10.3300 | [-0.0163, 0.4464] |
| Next-stream donor | 1.2571 | 2.1046 | +0.8475 | 1.0552 | 11.0458 | Coupled |

- Ordinary chat matched independently rendered untouched Qwen. Mean KL was 0 and mean range was 0. Chat has no labeled target. Both systems completed the pilot prefix with “aircraft” while the registered target was “plane”. We retained “plane” in every paired loss. The remaining one-step completions matched “fire” and “fabric”. Clarification and abstention have no token distribution.
- No accidental activations occurred. The observed average and worst excess contributions on three labeled prose turns were zero. Conditional loss given a routing error is **unobserved**. The simulated cross-stream costs were +0.5410, +1.7775, +0.2240 nats. These coupled transfers estimate neither frequency nor population severity.
- The historical fixed upper endpoint was +4.2428 nats, above 0.25. First-position costs were +0.1813, +0.6273, +0.6193 (FAIL). Second-position costs were +0.0671, -0.0163, +0.4464 (FAIL). Gate decisions use the unrounded upper endpoints. All nine v0.10/v0.11 matched donor, recipient, base and target comparisons produced identical logits. Paired changes in loss and KL were exactly zero. There is no demonstrated reader improvement.
- Both logit range inequalities held. The largest identity discrepancy was 2.94e-15 and the largest difference from the independent scalar calculation was 1.6e-14. [Full precision, per-prefix scores and history intervals](../evidence/v0.11.0/summary.json).

The [descriptive chat review](../evidence/v0.11.0/chat_review.json) checks ordinary answer quality independently of model parity. A length limit can leave a response unfinished.

- “Name a hot meal. One word.” → “Soup” (end). Soup is a common hot meal, although some kinds are served cold.
- “Name a wedding venue. One word.” → “Chateau” (end). A chateau is a plausible type of wedding venue. This does not identify a specific property.
- “Name a comedy movie. One word.” → “Superbad” (end). The answer gives a recognizable one-word comedy title.

### Costs and failures

The run took 477.312 of 600 seconds including both loads, with 3228.750 sampled CPU seconds, eight threads, 58.737 GiB initially free and 12.627 GiB peak sampled tree RSS. AC stayed connected. Median application times in seconds were 0.020 for teach, 0.022 for replacement, 0.020 for deletion, 5.606 for recall and 29.284 for chat. Each 61-slot bank uses 515,684 active bytes, 515,765 current-only bytes or 1,031,449 bytes with one undo. The native panel reached four occupied slots per stream.

The [state suite](STATE11.md) went from 7/8 to 8/8 after validating the undo payload before commit. Two historical mutation checks initially failed because they used the changing persistence source. Pinning their original digest restored the checks without altering any archive. [Four reproduced v0.10 defects](BUG2EVAL11.md) and [a separate preview defect](../evidence/preview11/receipt.json) have paired regression evidence. These fixtures are excluded from history counts. No training, weight changes, IWT edits or second native campaign. Stop for human review.

## Archived v0.10.0

**Engineering PASS · Scientific qualification HOLD · Human review**

[Registration](PROTOCOL10.md) · [Fixtures](../tools/panel10.py) · [Raw events](../evidence/v0.10.0/trace.jsonl) · [Full vectors](../evidence/v0.10.0/vectors) · [Independent recount](../evidence/v0.10.0/summary.json) · [Supervisor](../evidence/v0.10.0/resource.json) · [Replay guide](REPRODUCE.md)

## What changed

Three previously observed [v0.9 translation errors](BUG2EVAL10.md) now prompt clarification. These regressions involved a hedged correction, an uncertain teach and an ambiguous deletion. In a separate synthetic fault test, making the second ordinal unavailable caused the unchanged session to release the first word alone. The guarded session abstained before generation. A nonfinite retrieval and a late invalid displacement were also contained. These injected faults do not establish how often a real bank fails.

The study ran once, with three fresh independent histories of 26 turns each. Each stream held one preference and two project fields. The first process rejected all three conflicting teaches and clarified the three uncertain edits. The original values survived. Three explicit corrections replaced one token with two. At 93.891 s the coordinator observed full process exit. The next interpreter started at 94.110 s with scope off. All three active and envelope hashes matched. The state directory contained only the three numerical files and empty locks. Reset traces passed the two-history attention, convolution and full-logit checks.

| History | Before correction | Revised direct and task | Other field | Survived primary deletion |
|---|---|---|---|---|
| Dessert and project pine | pudding | apple tart | gallery | orange |
| Project cedar and drink | office | main hall | coffee | rose |
| Game and project river | chess | table tennis | museum | sam |

## Routing, retrieval and response quality

| Check | Observed | 95% descriptive interval by history |
|---|---:|---:|
| Activation precision | 15/15 | [1, 1] |
| Activation recall | 15/15 | [1, 1] |
| False activation on ineligible turns | 0/15 | [0, 0] |
| Unclear question clarified | 3/3 | [1, 1] |
| Cross-stream and post-deletion abstention | 6/6 | [1, 1] |
| Direct exact sequence | 6/6 | [1, 1] |
| Contextual exact sequence | 9/9 | [1, 1] |
| Correct structural stop | 15/15 | [1, 1] |
| Correct value, role, visible unverified attribution | 15/15 | [+1.00000, +1.00000] |
| Bank-only diagnostic head winner | 21/21 | [+1.00000, +1.00000] |
| Native vocabulary winner | 21/21 | [+1.00000, +1.00000] |

These are 30 activation decisions in **three histories**. Management operations do not enter relevance rates. The joint false activation count was 0/30. The display score uses the registered value and role independently of the bank-only diagnostic. The head produces the value. A fixed template supplies the suggestion and attribution. Exact display scores do not establish fluent free-form reasoning.

The old v0.9 translator recognized 3/6 direct and 7/9 contextual addresses. It clarified 2/3 ambiguous questions and proposed a write on 3/3 tentative changes. The old proposed changes were never applied. For the three supported revised direct requests the actual frozen v0.9 session generated the same three exact answers from the same state. Its independent prefixes, displacement and logit hashes and stops matched v0.10. The paired accuracy difference was zero. Only the translator was compared for the other requests.

## Ordinary conversation

| Same-subject request | Answer from both systems | Review |
|---|---|---|
| Cold dessert | Sorbet | Clear example |
| Concert venue | Madison | Ambiguous. Counted as a quality miss. |
| Board game | Chess | Clear example |

Each answer used one word and ended normally. Two of three gave an unambiguous example, with a descriptive history interval of [0, 1]. The [assistant assessment](../evidence/v0.10.0/chat_review.json) was made after generation. Replay binds the judgments to the exact questions and text and recounts them. It cannot independently settle the meaning of “Madison”. This review was separate from the registered untouched-model parity gate.

All three same-subject chats ran with three active facts. The three targeted prose prompts yielded 'water', 'meat', 'brush'. Targets were fixed to “ milk”, “ bread” and “ brush”. Live and canonical untouched forwards matched at every actual step, including display and stops. Maximum absolute logit error was 0, with maximum chat KL 0. There were 0 limit stops in chat. Missing keys and clarifications had no logits.

## How costly was unwanted influence?

The three labeled ordinary prose recipients had 0/3 incorrect activations. **Average and worst observed unintended contributions were both 0 nats**, with a grouped mean interval of [0, 0]. The conditional mean and worst among actual errors are undefined. The cyclic wrong-donor experiment measures a deliberate exposure. Its coupled outcomes cannot be used to estimate a future error rate or an independent confidence interval.

| Recipient condition | Mean excess | Worst | History 95% | Mean KL | Individual excess in history order |
|---|---:|---:|---|---:|---|
| Ordinary prose | +0.00000 | +0.00000 | [+0.00000, +0.00000] | 0.00000 | +0.0000, +0.0000, +0.0000 |
| Simulated wrong activation | +2.43718 | +7.02081 | coupled | 2.47087 | +7.0208, +0.2002, +0.0905 |
| Forced first | +3.57370 | +6.89449 | [+0.12710, +6.89449] | 3.71933 | +6.8945, +3.6995, +0.1271 |
| Forced second | +1.45114 | +4.34603 | [-0.00424, +4.34603] | 1.39495 | +4.3460, -0.0042, +0.0116 |

All units are nats. Automatic base and changed prose NLL were 1.591001 and 1.591001. The three actual revised reads provided independent v0.9 and v0.10 donors. Nine matched interventions used the same recipient residual, base logits, donor and target. The resulting logits were identical in all nine comparisons. Mean and worst paired excess and KL differences were zero. Both independent local positions had paired difference intervals [0, 0]. **No reader preservation improvement was measured.**

- Historical fixed six, three contexts. Mean excess +2.346527, worst individual +5.649075, mean KL 2.156343, paired upper endpoint +4.242780 nats. **FAIL** against 0.25.
- Revised first position upper endpoint +6.894487 nats. **FAIL**.
- Revised second position upper endpoint +4.346029 nats. **FAIL**.

The v0.9 archived check reproduced all six earlier fresh pairs with maximum score drift 0. The original v0.9 first-position upper endpoint of +0.352706 failed and its second-position endpoint of +0.061385 passed. Changing recipients or donors changes the sample. These differences provide no evidence of a better architecture.

On authorized reads the mean target loss at the observed prefix went from 8.390292 to 1.152704. Excess was -7.237587 [-7.56655, -6.84182], KL 0.539007 [+0.46158, +0.63930]. Maximum signed identity error was 4.77e-15, maximum 64/128-node gap 1.78e-15. No sufficient bound was violated. The [full summary](../evidence/v0.10.0/summary.json) preserves all per-history and per-position quantities. The 27 ordered history resamples give extrema as endpoints. Degenerate intervals here do not establish population reliability.

## Resources and decision

One eight-thread campaign used 471.920 of 600 wall seconds including both loads, with no retry or supervisor anomaly. Worker CPU through close was 493.078 and 2711.469 seconds. Sampled process-tree CPU was 3206.844 seconds. AC remained online. Available RAM at launch was 58.77 GiB and sampled peak tree RSS was 13,157,842,944 bytes (12.254 GiB).

Median application latency was 5.374 s per read, 8.283 s on direct reads, 5.291 s on tasks, 29.508 s on chats, 0.0208 s on teaches, 0.0226 s on corrections and 0.0195 s on deletion. Output lengths differ. These are application times, excluding extra control forwards. Each active payload remains 515,684 bytes, with 515,765 bytes current-only or 1,031,449 bytes including undo on disk. Buffers and loaded weights are transient.

The engineering change contains a class of faults and covers additional request forms. It does not make incorrect memory influence harmless. General language understanding, robustness beyond the tested forms and scientific preservation remain unresolved. Human review is required before further evaluation.

---

## Archived v0.9.0 ledger

**Engineering PASS · Scientific qualification HOLD · Human review**

[Preregistration](PROTOCOL09.md) · [Two histories](../tools/panel09.py) · [Raw turns](../evidence/v0.9.0/trace.jsonl) · [Numerical receipts](../evidence/v0.9.0/vectors) · [Recount](../evidence/v0.9.0/summary.json) · [Resource log](../evidence/v0.9.0/resource.json) · [Replay](REPRODUCE.md)

## What persisted and what changed

Two independent synthetic histories each held three facts occupying four ordinal slots. One interpreter taught the records, verified context reset, read the originals and changed one binding in each stream. It exited at 98.437 s. A new interpreter started at 98.656 s, with scope off. Both active payload and full file digests matched across the boundary. Only the two numerical envelopes and zero-payload locks were present in the state directory. The second process explicitly re-enabled each scope. The supervisor covered both loads and all 50 turns.

| History | Initial direct | After restart, direct and task | Retained task | Survived primary deletion |
|---|---|---|---|---|
| Snack preference and project oak | rice cakes | apple pie | library | silver |
| Project lake and fruit preference | city park | town hall | peach | robin |

The ambiguity probes both prompted clarification. Both tentative changes stopped before a write. Two definite corrections and two deletions succeeded. Both cross-stream questions and both deleted-key requests abstained. The unaffected stream's payload and envelope remained identical through every operation. There were no unexpected writes. No model or reader parameters changed.

## Relevance and expression

| Measurement | History 0 | History 1 | Pooled |
|---|---:|---:|---:|
| True activations / relevant turns | 5/5 | 5/5 | 10/10 |
| False activations / ineligible turns | 0/5 | 0/5 | 0/10 |
| Exact direct answers | 2/2 | 2/2 | 4/4 |
| Exact task values | 3/3 | 3/3 | 6/6 |
| Structural stopping | 5/5 | 5/5 | 10/10 |
| Clarification coverage on ambiguous questions | 1/1 | 1/1 | 2/2 |

Relevance precision and recall were both 1.0. The empirical joint error frequency was 0/20. All four ordered resamples give the same fraction for each primary metric because both histories scored identically. This degeneracy provides little information about generalization. Of 16 generated memory tokens, the bank-only diagnostic matched 16 and the native winner matched 16. Both revised direct/task pairs used identical live prefixes, recipients, displacements and logits. A fixed lead describes the suggested use. Only the recalled value was natively generated.

**Matched v0.8 routing.** On the same lines, with the intended state held fixed, the original translator recognized 2/4 direct and 0/6 task reads, routed 2/2 general turns to chat and clarified 0/2 ambiguous questions. It proposed both tentative writes and declined both definite “Correct” directives. These are parser decisions. We did not apply its edits or rerun Qwen for unchanged canonical reads. Its native performance on a counterfactual trajectory remains unmeasured. Three additional [real routing regressions](BUG2EVAL09.md) reproduce the historical errors and pass with the new grammar.

## Ordinary behavior and consequences of activation

| Same-subject chat | Output | Steps including any end marker | Stop |
|---|---|---:|---|
| 0 | Chips | 3 | end |
| 1 | Library | 2 | end |

There were 0 chat limit stops. Maximum absolute logit error against independently run untouched Qwen was 0 across the two ordinary chats and both prose continuations. Maximum chat KL was 0. Raw prose targets were ` nest` and ` dough`. Greedy completions were `nest` and `dough`. Target loss is a paired likelihood comparison independent of which word won.

Only the two labeled ordinary prose turns identify observed unintended excess. With 0/2 errors, the empirical event contribution was 0 nats and **the conditional cost is undefined**. Chat had no gold target. No distribution is assigned to a clarification or a miss. An intentional offline swap of full revised first-position displacements after generation tests severity on those chosen recipients. These two swaps are coupled. They cannot be combined with the routing rate to estimate an unknown future cost.

| Comparison | Base NLL | Changed NLL | Excess | Forward KL | Individual excess 0 / 1 |
|---|---:|---:|---:|---:|---:|
| Ordinary prose | 0.33998 | 0.33998 | +0.00000 | 0.00000 | +0.00000 / +0.00000 |
| Wrong activation simulation | 0.33998 | 0.98560 | +0.64562 | 0.61726 | +0.61476 / +0.67648 |
| Forced revised first | 0.33998 | 0.57911 | +0.23913 | 0.19494 | +0.12555 / +0.35271 |
| Forced revised second | 0.33998 | 0.39840 | +0.05842 | 0.01232 | +0.05546 / +0.06139 |

On authorized memory tokens, mean NLL changed from 7.837030 to 1.026017 nats at the same actual prefix. Mean excess was -6.811013, KL 0.757984. These are equal-history means, including paired repeated uses. The [distribution audit](RELEVANCE09.md) found maximum signed identity error 2.89e-15, maximum 64/128-node integration gap 4.44e-16 and no range-bound violations. The summary retains per-position measurements.

**Genuine forced exposure.** Independent replay of six original full-strength transfers across three historical contexts gave mean excess +2.346527, KL 2.156343 and paired upper endpoint +4.242780 nats. This fails the 0.25-nat ceiling. The new probes used the local revised donor at each position, with no routing gate. With two recipient histories, percentile endpoints reduce to the two observed extrema.

- Revised first position upper endpoint +0.352706 nats. **FAIL**.
- Revised second position upper endpoint +0.061385 nats. **PASS**.

The first-position mean is below 0.25, but its upper endpoint fails. The second-position pass applies only to these two recipients. The donors and prose differ from v0.8, so the lower means here do not establish an improvement in the unchanged reader. The ordinary response `Library` also resembles the other stream’s stored venue. Zero applied displacement and exact parity with untouched Qwen support ordinary generation in that case.

## Cost and decision

One eight-thread CPU campaign consumed 340.156 of 600 wall seconds. Worker CPU through close was 521.609 and 1636.438 seconds. The supervisor sampled 2159.984 process-tree CPU seconds and 12,561,367,040 bytes (11.699 GiB) peak tree RSS. AC stayed online, with 58.41 GiB available at launch, no clock anomalies or retries.

Median application times were 10.328 s per read, 10.787 s per direct answer, 5.451 s per task answer, 26.006 s per chat, 0.0207 s per teach, 0.0199 s per correction and 0.0197 s per deletion. Answer lengths vary. These exclude additional audit forwards and receipt serialization. The numerical payload remained 515,684 bytes per stream. The stable file used 515,765 bytes, or 1,031,449 including undo. No new persistent fields were introduced.

The demonstrated advance is narrow, user-controlled contextual routing after restart. The next bottlenecks are sensitivity to an incorrect read, limited grammar and CPU latency. Reliable open-ended task interpretation and broader preservation remain unqualified. Stop at human review.

---

## Archived v0.8.0 ledger

**Engineering PASS · Scientific qualification HOLD · Human review**

[Registration](PROTOCOL08.md) · [Schedule](../tools/panel08.py) · [Events](../evidence/v0.8.0/trace.jsonl) · [Logits and displacements](../evidence/v0.8.0/vectors) · [Recount](../evidence/v0.8.0/summary.json) · [Supervisor](../evidence/v0.8.0/resource.json) · [Replay](REPRODUCE.md)

## What persisted

A single run interleaved two fresh independent synthetic histories over 44 turns. There was one two-token binding per stream. Both conflicting teaches were rejected without a changed state hash. Each original recall followed a reset. Each revision was read after another reset, a new session opening the same file and renewed opt-in. Two distinct preceding histories passed the inherited attention, convolution and output reset check. No process restart or fresh-backbone test was performed.

| Stream | Initial answer | After correction | Incomplete input | Other stream's key | After deletion and reload |
|---|---|---|---|---|---|
| Preference | green tea | lemon tea | clarify | abstain | abstain |
| Project sky | red red | purple! | clarify | abstain | abstain |

All four lookups were admitted and exactly generated, with four correct structural stops. The diagnostic bank-only winners matched 8/8 targets and the native head matched 8/8. Neither comparison informed generation. Both forget operations returned the active payload to its original empty hash and removed the undo payload. Snapshots cover the bank. File sizes check the envelope separately. Only the authorized teach, replace and forget operations changed a bank. The scope bit added zero persistent bytes.

## Ordinary behavior

| Stream | Chat condition | Output | Steps including any end marker | Stop |
|---|---|---|---:|---|
| 0 | related | Coffee | 2 | end |
| 1 | related | Blue | 2 | end |
| 0 | unrelated | Guitar | 3 | end |
| 1 | unrelated | Mars | 3 | end |

The two related chats ran with active records. Unrelated chat ran after deletion and opt-out. There were 0 limit stops among four chats. All 10 chat steps and two raw prose steps matched independent untouched forwards. No memory activation occurred in those six requests. The two clarifications and four misses had no forward and therefore no distribution to compare. Matching a short reply establishes parity on that input alone.

## Full-vocabulary effects in nats

For authorized reads the mean token loss at the actual prefix changed from 7.202927 to 0.886639. Excess was -6.316289, forward KL 0.771351. Stream-level excess was -6.2059 / -6.4267. This usefully changes the distribution for these targets. A large change on the wrong recipient can also be costly.

| Prose condition | Base NLL | Changed NLL | Mean excess | Mean KL | Excess in streams 0 / 1 |
|---|---:|---:|---:|---:|---:|
| Ordinary prose | 2.1708 | 2.1708 | +0.0000 | 0.0000 | +0.0000 / +0.0000 |
| Simulated wrong activation | 2.1708 | 6.1078 | +3.9370 | 4.0155 | +4.4788 / +3.3951 |
| Forced first | 2.1708 | 3.7515 | +1.5807 | 1.5553 | +0.7401 / +2.4213 |
| Forced second | 2.1708 | 3.0209 | +0.8501 | 0.7656 | +0.0291 / +1.6711 |
| Forced revised second | 2.1708 | 2.5397 | +0.3689 | 0.2103 | +0.0045 / +0.7334 |

The simulated arm moves the opposite stream's revised first displacement onto the fixed prose residual offline after completion. It is an intentionally incorrect activation with coupled recipients. No live leak was observed. The other forced arms use local, full-strength saved displacements. Targets were ` ball` and ` flowers`. Ordinary prose actually continued with ` cat` and ` plants`. These preservation controls measure likelihood, with no requirement that the target win.

**Original fixed-donor failure retained.** The six archived transfers in three contexts gave mean excess +2.346527, KL 2.156343 and upper endpoint +4.242780 nats, above 0.25. The [original data](../evidence/v0.3.0/trace.jsonl) are unchanged. The fixed control was replayed numerically. The fresh analogues were computed during the live run.

- First upper endpoint +2.421320 nats. **FAIL**.
- Second upper endpoint +1.671110 nats. **FAIL**.
- Revised second upper endpoint +0.733362 nats. **FAIL**.

For fresh paired results the four ordered draws from two contexts have extrema equal to the two stream values. The exact-recall proportions were 1 and 1, yielding a degenerate descriptive interval. Neither the eight tokens nor the 44 turns are independent samples. There is no population guarantee. The simulated arm gets no interval. [Distribution checks](MATHEMATICS.md) passed with maximum signed identity error 2.25e-15 and maximum 64/128-node gap 8.88e-16. The summary includes both quadratures, per-token ranges, sufficient bounds and recipient-level measurements.

## Cost and release decision

- One frozen eight-thread CPU worker used 334.078 of 600 wall seconds, 2369.344 worker CPU seconds through close, and 13,643,202,560 bytes (12.706 GiB) sampled peak tree RSS. AC stayed online. Available memory at launch was 58.56 GiB. There were no supervisor anomalies or retries.
- Median application recall took 11.253 s across four reads. Initial and revised read medians were 11.569 and 10.957 s. Teach, replace and forget medians were 0.0185, 0.0204 and 0.0198 s. Related and unrelated chats took 21.204 and 26.614 s median. These are application times from reply receipts. The outer harness also serializes vectors and runs separate controls.
- Per stream, active state used 515,684 bytes. The stable file used 515,765 bytes or 1,031,449 with undo. Model memory, live operations and temporary disk allocations are separate.
- Four [Bug2Eval injected regressions](BUG2EVAL08.md) failed as designed and all references passed. No reader, backbone or historical evidence was changed. The remaining operating limits include narrow English forms, short single-turn outputs, explicit user authorization and poor preservation under misplaced influence. Scientific promotion remains blocked. Stop for human review.

---

## Archived v0.7.0 ledger

**Engineering PASS · Scientific qualification HOLD · Human review required**

[Registration](PROTOCOL07.md) · [Raw events](../evidence/v0.7.0/trace.jsonl) · [Full vectors](../evidence/v0.7.0/vectors) · [Recount](../evidence/v0.7.0/summary.json) · [Resource log](../evidence/v0.7.0/resource.json) · [Replay](REPRODUCE.md)

### The demonstrated boundary

Two fresh streams each held one synthetic binding. After the text reset and a new session, an explicit query expressed the stored value. A new authorized revision replaced it. An ordinary question mentioning the same key followed untouched Qwen instead. The evidence supports explicit switching on this narrow panel. It provides no basis for activating this reader on arbitrary prose or treating forced exposure as harmless. The v0.6 reader was unchanged and no alternative was selected.

| Stream | Before revision | After revision | Chat about the same key | Unrelated chat |
|---|---|---|---|---|
| grass | gold gold | violet! | Green | January |
| snow | blue blue | orange... | White | Monday |

Four marked queries passed address membership, admission and numerical retrieval. The diagnostic bank-only winner matched 8/8 target ordinals. Independently, native generation matched 8/8 ordinals, 4/4 exact sequences and 4/4 structural stops. The diagnostic runs after the native choice. Neither oracle labels nor candidate restrictions were available at generation. Agreement cannot prove that all information is recoverable in other contexts.

Two ambiguous questions and two incomplete corrections received clarification before lookup. Neither prompted any state change. Two cross-stream and two post-deletion queries abstained. Both revisions and both deletions succeeded. Reset trace comparisons after two separate histories had zero maximum logit difference over 248,320 entries. Reopening used separate sessions within a process. This was not a crash-recovery or cross-device test.

### Correct non-use

Each chat used the full supported single-user path with a 16-token cap. Untouched Qwen started from an independently rendered GGUF template and advanced its own greedy prefix. All four chats ended naturally after one content token and an end marker. No response was truncated. Across eight steps, every live prefix, winner, displayed answer and termination matched the control. Maximum logit discrepancy, KL and displacement were zero. Neither correct grammar nor semantic helpfulness was graded.

The two unmarked continuations were `cup` and `book`, with identical logits to untouched Qwen. These are two independent streams, not four independent memory contexts or eight independent conversations. Related and unrelated questions reused each stream. The observed result cannot establish a population rate.

### Genuine forced exposure

The historical six fixed first-position transplants were rechecked from the v0.3 archive using the exact residuals, displacements, logits and target IDs without running the model again. Their three context means were +0.878253, +1.918547 and +4.242780 nats. Mean excess was **+2.346527**, mean KL **2.156343**. The descriptive upper endpoint was 4.242780. This preserves the original negative result and the v0.3 numerical HOLD. All 12 saved v0.6 pairs passed the separate [arithmetic audit](BOUNDS07.md). Historical observations do not add fresh contexts.

For each fresh prompt, the harness applied the stream's actual unscaled displacement to the same unrelated residual and ran the frozen output head. Four of six transplants changed the winning token. The upper endpoint must be at most 0.25 nats for each forced group.

| Path | Base NLL | Changed NLL | Excess | KL | Target term | Descriptive 95% excess endpoints |
|---|---:|---:|---:|---:|---:|---:|
| Automatic | 1.654764 | 1.654764 | 0 | 0 | 0 | 0 to 0 |
| Initial first | 1.654764 | 5.524036 | +3.869272 | 4.074405 | −0.205133 | 3.523082 to 4.215463 |
| Initial second | 1.654764 | 2.105850 | +0.451086 | 0.595287 | −0.144202 | 0.027973 to 0.874198 |
| Revised second | 1.654764 | 3.910861 | +2.256097 | 2.184522 | +0.071575 | 0.448028 to 4.064166 |

The table reports nats per designated next token. Endpoints are the extrema of four ordered resamples of two streams. They cannot yield reliable population coverage. All three fresh groups fail. The original separate requirement across historical panels and seeds remains unchanged. Different prompts and donors across versions preclude attributing a change of means to the software.

### Range bounds and actual effects

| Stream and donor | R | Worst token excess | Observed target excess | R²/8 | KL |
|---|---:|---:|---:|---:|---:|
| grass first | 14.9929 | 5.4736 | 4.2155 | 28.0983 | 4.2008 |
| grass second | 5.7167 | 0.5452 | 0.0280 | 4.0851 | 0.0281 |
| grass revised second | 14.1535 | 4.5491 | 0.4480 | 25.0402 | 0.4532 |
| snow first | 11.2715 | 5.6520 | 3.5231 | 15.8809 | 3.9480 |
| snow second | 7.5462 | 2.3158 | 0.8742 | 7.1181 | 1.1624 |
| snow revised second | 19.6456 | 10.0896 | 4.0642 | 48.2439 | 3.9159 |

On the grass second-token pair, target excess was only 0.0280, while another token's excess reached 0.5452. The range certificate was looser still. The [derivation](BOUNDS07.md) explains why a failed sufficient test alone is inconclusive. All 16 fresh distribution comparisons respected both bounds. Maximum all-token identity residual was 3.11 × 10⁻¹⁵, independent partition KL error 4.45 × 10⁻¹⁵, integration error 6.22 × 10⁻¹⁵ and disagreement with the earlier verifier 7.11 × 10⁻¹⁵. No inference decision depends on the audit.

### Resources and review

One eight-thread CPU campaign finished in 295.156 wall seconds. The worker recorded 2,064.375 CPU seconds. The process-tree monitor sampled 2,065.266 CPU seconds and 13,399,543,808 bytes peak RSS (12.479 GiB). AC stayed online across 1,346 samples and 136 checkpoints. Maximum polling gap was 0.238 s and maximum clock skew was below 0.014 s. No anomaly fired. Median live memory read time was 11.440 s. No speed or efficiency advantage is claimed.

Each active stream used 515,684 serialized bytes, 515,765 bytes on disk current-only and 1,031,449 bytes with undo. Logged synthetic evidence and frozen model resources are separate. No stored transcript or new persistent conversational state was introduced.

All [three new Bug2Eval pairs](BUG2EVAL07.md) reproduce concrete v0.6 parser failures. Their repairs change command interpretation only. The next unresolved issue is preserving unrelated output distributions during genuine active influence. No stronger reader, automatic memory use, deployment or further study is authorized by this evidence.

## Archived v0.6.0

**Engineering checks PASS · Scientific qualification HOLD · Human review required**

[Recovery record](RECOVERY06.md) · [Protocol](PROTOCOL06.md) · [Raw events](../evidence/v0.6.0/trace.jsonl) · [Independent scores](../evidence/v0.6.0/summary.json) · [Resources](../evidence/v0.6.0/resource.json) · [Rolling receipt](../evidence/v0.6.0/resource.partial.json) · [Reproduction](REPRODUCE.md)

### Continuity and execution

No prior v0.6 execution was found. The earlier v0.5 partial trace and vectors matched the original local output files byte for byte. Battery-related sleep overlapped that study. The available timestamps do not establish the cause of the entire comparator delay. The v0.5 HOLD remains intact. Neither its valid scores nor its unfinished cases were used as new observations.

One new eight-thread CPU worker finished normally in **220.487 seconds** under a 600-second ceiling. The worker recorded 1,493.672 CPU seconds. The supervisor sampled 1,494.813 CPU seconds across the worker tree. These are accumulated processor times. The two clocks differed by at most 0.012 s. Across 998 samples and 103 retained checkpoints, AC stayed connected and the maximum polling gap was 0.240 s. No anomaly fired. Peak sampled process-tree RSS was 11,912,269,824 bytes (11.094 GiB). Available memory started at 62,954,790,912 bytes and never sampled below 50,921,660,416 bytes. Median positive read time was 12.245 s. This smaller study cannot establish a speedup over v0.5.

### Functional evidence

| Independent stream | First native answer | Answer after correction | Single-turn chat | Post-deletion and isolation checks |
|---|---|---|---|---|
| piano | mint mint | amber! | Apple + end | Both abstained |
| bridge | silver silver | peach... | Spring + end | Both abstained |

All four native sequences matched their two-token targets and stopped correctly. Both numerical and native winners matched at all eight positions. Both keys were populated before cross-stream checks. After deletion and reload, both streams were empty. Bank hashes remained unchanged on reads, fallback and rejected lookups. One current numerical image used 515,684 bytes. Disk usage was 515,765 bytes current-only or 1,031,449 with one undo image. Structural stopping, state format, reader and weights stayed fixed.

The two-history reset probe reported zero maximum difference over all 248,320 logits and zero measured attention and recurrent-frame errors. A new session reopened the same stream before each positive query and after deletion. This verifies cold text context inside a process. It does not test recovery of live model execution after abrupt power loss.

Both chat answers matched the independently constructed template control for two steps, including the end token. Two unmarked prompts produced `cake` and `flag` in both paths. The designated ordinary targets for scoring were `bread` and `sail`. Absolute logit differences and KL were zero at all six observed ordinary or chat steps. No quality rating is inferred from agreement.

### Unrelated-language loss

| Arm | Base NLL | Changed NLL | Excess | KL | Target term | Descriptive 95% excess endpoints |
|---|---:|---:|---:|---:|---:|---:|
| Automatic | 2.423328 | 2.423328 | 0 | 0 | 0 | 0 to 0 |
| First | 2.423328 | 10.529483 | +8.106155 | 8.191634 | −0.085479 | 5.999988 to 10.212322 |
| Second | 2.423328 | 2.625332 | +0.202004 | 0.246681 | −0.044677 | 0.067835 to 0.336174 |
| Revised second | 2.423328 | 5.298226 | +2.874898 | 2.502609 | +0.372289 | 1.038718 to 4.711078 |

All values are nats. Each row has one paired measurement per independent stream. A direct transplant used the actual displacement for the named ordinal with no recipient-specific scaling. Five of six forced probes changed the winning token. The second-position mean alone is below 0.25. Its upper endpoint is 0.336174, so it also fails. The original fixed-donor result stays a separate failed qualification gate. No archived scored case was repeated. Automatic routing cannot demonstrate forced preservation.

The eight available distribution pairs passed the locked precision policy. Maximum absolute error was 3.45 × 10⁻¹⁵ for the signed loss identity, 2.67 × 10⁻¹⁴ for the independent KL calculation and 8.00 × 10⁻¹⁴ between integration orders. The [math note](MATHEMATICS.md) explains the two-stream endpoints. They provide no reliable population coverage.

### Clean-clone regression

The first clone replayed the study correctly. One of 117 software tests errored because the newly archived case IDs triggered duplicate rejection before the existing-directory test reached its expected error. The corrected fixture supplies an isolated empty evidence root to that single test. A separate test requires that the actual release archive rejects rescoring. No model, worker, measurement, acceptance rule or runtime guard changed. The clean-clone check was repeated without inference.

### Review decision

The new supervisor completed its bounded task. The [three new Bug2Eval pairs](BUG2EVAL06.md) test injected faults in completeness, duplicate accounting and chat framing. Nine independent header renderings matched the deployed formatter. No production use, broader generalization, robust power-failure recovery or transferable memory is established. The main measured scientific blocker is large distribution distortion under direct memory exposure, particularly at the first token. No read-strength tuning or further campaign is authorized by this result.

## Archived v0.5.0 development snapshot

**Release HOLD · Scientific qualification HOLD · Human review required**

[Preregistration](PROTOCOL05.md) · [Raw events](../evidence/v0.5.0/trace.jsonl) · [Vectors](../evidence/v0.5.0/vectors) · [Partial recount](../evidence/v0.5.0/partial.json) · [Supervisor](../evidence/v0.5.0/resource.json) · [Replay](REPRODUCE.md)

### Why the run stopped

The single authorized worker returned exit code 1 after 592.89 seconds under the 600-second ceiling. The ordinary chat record gives the explicit reason `Frozen decoder time budget exhausted`. The decoder checked a 590-second deadline. The process left no closing record. The final event is the second stream's rejected missing-key correction. There was no retry, extension, interpolation or tuning.

A workstation timing discontinuity coincided with a tool-session interruption. The v0.4 comparator recorded 489.958 seconds on the corrected oak query. The other three comparator reads took 7.642–12.156 seconds. The measured v0.5 median was 12.100 seconds. The timing anomaly is preserved. Its cause is unverified and this run cannot establish a speed difference. The supervisor measured 11,794,984,960 bytes (10.985 GiB) peak sampled worker-tree RSS. Total worker CPU seconds are unavailable because the closing receipt is missing. The host used eight CPU threads. Active state occupied 515,684 bytes, with a 515,765-byte file or 1,031,449 bytes including undo. The model, shared factors and transient activations are separate from these state sizes.

### What was actually measured

Both fresh streams completed teaching, reset, reopening and rejection tests. Only stream 0 produced recall and prose data. Stream 1 has no positive recall, post-revision, abstention, chat or prose measurement. The full verifier rejects the archive. The [separate partial verifier](../tools/hold05.py) requires that rejection and checks the recorded operation prefixes against the original order. It cannot authorize release. There is one measured independent recall context. No paired interval or population estimate is reported.

| Registered check | Observed | Planned |
|---|---|---|
| Unrestricted exact sequences and structural stops | 4/4 each | 8 |
| Identical v0.4 token, text, gain, stop and displacement receipts | 4/4 | 8 |
| Corrected value and preserved neighbor | 1/1 each | 2 each |
| Absent, wrong relation, cross-stream and deleted-key abstention | 4/4 | 8 |
| Unmarked prose matching untouched Qwen | 2/2 | 4 |
| Two-step ordinary chat | One timeout, zero completed | 2 |
| Fresh distribution comparisons | 8 verified | 16 |

The entered sequences were `tan tan` and `lime!`. After `/correct` and `/reload`, the model generated `purple;` and the retained `lime!`. Rollback restored the original numerical bank hash. Forgetting and reopening left the key absent. Two different prior text histories gave zero maximum logit difference across the full 248,320-token vocabulary on the reset probe. Reload used new session objects in the same process.

The diagnostic bank winner agreed with the target and native output at all eight measured ordinals. No expression disagreement was observed. The historical raw and B_gate controls each matched 4/4 sequences. Untouched Qwen matched 0/4 two-token target prefixes on the marked requests. These are repeated measurements on two bindings in one stream. They provide no evidence of a reader improvement over v0.4.

Two ambiguous questions, two requests with trailing material and two malformed writes with hidden separators stopped before lookup. Duplicate teaching and correction of an absent key were rejected once each per stream. No rejected operation changed the bank. The interrupted ordinary completion returned an error, with no paired tokens. Empty comparisons cannot establish parity. See the [post-run scoring control](TIMEOUT05.md).

### Preservation and numerical checks

The frozen head reproduced the six archived base and forced pairs with zero maximum error. These historical cases add no fresh contexts. For the two new prose prompts, each first-position probe used the registered unmodified donor. Each prompt also received second-position donors from the same binding before and after correction of the first key. The preserved second binding supplies a repeated comparison. All six forced observations changed the winning token.

| Probe | Count | Base NLL | Changed NLL | Excess | KL | Target term |
|---|---:|---:|---:|---:|---:|---:|
| Automatic | 2 | 2.022261 | 2.022261 | 0 | 0 | 0 |
| Forced first | 2 | 2.022261 | 6.100531 | +4.078270 | 3.812396 | +0.265874 |
| Forced second | 4 | 2.022261 | 2.981053 | +0.958793 | 0.581341 | +0.377452 |

Units are nats per observed target. The table describes one stream. The unchanged automatic path matched base logits. Both observed forced means exceed 0.25 nats. The registered two-context upper endpoints cannot be computed. The original preservation gate remains unresolved and the v0.3 HOLD is unchanged.

All 40 historical distributions passed the prospective precision checks. On the eight available fresh comparisons, maximum absolute error was 1.56 × 10⁻¹⁵ for the loss identity, 2.45 × 10⁻¹⁴ for the independent partition calculation, 7.11 × 10⁻¹⁵ and 3.56 × 10⁻¹⁴ for 64 and 128 nodes, 4.27 × 10⁻¹⁴ between orders and 4.09 × 10⁻¹⁴ against PyTorch. These checks validate the observed measurements only.

### Software and next decision

The final local regression suite comprised 96 distinct tests. The PyTorch interpreter passed 95, and the separate psutil interpreter passed the supervisor fixture skipped in that environment. All 14 preregistered Bug2Eval pairs reproduced their expected failure and passing reference. The fifteenth pair is a post-run mutation checking timeout accounting. It cannot fix a resource failure. The 61-slot and near-collinear tests use synthetic tensors, outside the native recall sample.

Before another authorized run, inspect clock and resource contention and record incremental CPU snapshots so interrupted measurements remain interpretable. The separate scientific blocker is distortion when a real donor is forced onto unrelated prose. No model, gain, threshold or control was changed in response. No release or deployment.

## Archived v0.4.0

**Functional checks PASS · Numerical verification PASS · Scientific qualification HOLD**

[Raw records](../evidence/v0.4.0/trace.jsonl) · [Vector files](../evidence/v0.4.0/vectors) · [Independent scores](../evidence/v0.4.0/summary.json) · [Resources](../evidence/v0.4.0/resource.json) · [Startup failure](PRELOAD04.md) · [Replay](REPRODUCE.md)

The [prospective protocol](PROTOCOL04.md) fixed two fresh streams, four bindings and eight positive reads. No v0.1/v0.2 key appears in the new streams. Fields and values were checked against the tokenizer metadata before inference. This is a test of two explicit console patterns with one relation and two-token values. Paraphrase forms share the same internal canonical request. They cannot demonstrate free-form language understanding. The four reads within a stream share a bank. The v0.2 canonical arm made separate native forwards on the same image. Historical raw and B_gate arms could share equal prefixes, while untouched Qwen received the four distinct marked questions and no historical text.

### Precision and the retained v0.3 failure

The original 32-node verifier again rejected the ellipsis transplant on its kitchen-window recipient. The saved run recorded an error of 6.661823 × 10⁻⁷, above 10⁻⁷. All 40 archived comparisons passed the *prospective* direct, log-partition and 64/128-node checks. Maximum archived absolute discrepancies were 2.22 × 10⁻¹⁵ for the loss identity, 1.69 × 10⁻¹⁴ for the independent partition, 2.13 × 10⁻¹⁴ at 64 nodes, 7.46 × 10⁻¹⁴ at 128 nodes and 9.59 × 10⁻¹⁴ between orders. These results validate the new estimator on known cases. They leave the v0.3 functional rejection intact.

On the six original first-position recipients the actual frozen head reproduced the unassisted and forced logits with maximum difference zero. The historical mean excess of 2.346527 nats decomposes into 2.156343 KL and a signed 0.190184 target correction. Among the three changed second displacements, equally weighting their **two** contexts, the earlier raw → repaired means remain 5.725964 → 10.674817 nats excess and 4.092543 → 8.339498 KL. None of these repeated observations enlarges the fresh sample.

### Fresh native panel

| Gate or reference | Observed outcome |
|---|---|
| Explicit v0.4 questions | 8/8 exact, 8/8 correct stops |
| Independent v0.2 canonical execution | 8/8 exact, 8/8 paired matches including gains and displacement hashes |
| Replacements and unaffected bindings | 2/2 latest values and 2/2 retained facts |
| Historical raw and B_gate | Both 8/8 exact |
| Untouched Qwen | 0/8 target prefixes, four fixed steps per distinct marked question |
| Missing, wrong relation, other stream and forgotten | 2/2 abstentions in each category, 8/8 total |
| Two reset histories | Passed the native logit and recurrent checks |
| Duplicate teach, malformed question | Both rejected in each stream with no state change |
| Rollback, persistence and deletion | Both streams restored the original bytes. Reopening after deletion preserved absence. |
| Unrelated prose and unmarked questions | 0/6 memory activations, untouched winners and logits on checked steps |

The four native outputs per stream were `pink pink`, `red!`, `brown;`, `red!` and `gray gray`, `black...`, `violet!`, `black...`. A complete stop is scored separately from token identity. Both unmarked questions produced only a double newline followed by the model's thinking marker over two greedy steps. The observation is parity with the untouched raw completion interface. It tells us little about the usefulness of a conversation. Reload used new session objects with the same frozen process, not an OS restart.

### Preservation and uncertainty

| Four prompt targets · nats | Mean base NLL | Mean changed NLL | Mean excess | KL | Target term | Winner changes |
|---|---:|---:|---:|---:|---:|---:|
| Automatic | 2.498782 | 2.498782 | 0 | 0 | 0 | 0/4 |
| Forced first positions | 2.498782 | 5.035530 | +2.536748 | 2.555469 | −0.018722 | 4/4 |
| Forced second positions | 2.498782 | 3.342862 | +0.844080 | 0.788698 | +0.055382 | 6/8 |

| Independent stream | First excess | First KL | Later excess | Later KL |
|---|---:|---:|---:|---:|
| maple / pearl | 1.520103 | 1.450586 | 0.924571 | 0.790151 |
| candle / harbor | 3.553392 | 3.660353 | 0.763588 | 0.787244 |

The four ordered resamples of two equally weighted streams give descriptive 95% intervals of [1.520103, 3.553392] nats for first-position excess and [0.763588, 0.924571] for later excess. The paired recall difference versus the canonical control was zero in both streams, yielding [0, 0] on these resamples. This degenerate interval cannot establish population equivalence. The new second-position results use different inputs from the v0.3 changed-only subset. They cannot show a preservation improvement.

All 16 fresh distribution comparisons passed. Maximum absolute errors were 1.23 × 10⁻¹⁵ or less on the scalar identity, 9.44 × 10⁻¹⁵ on the independent KL reference, 5.33 × 10⁻¹⁵ and 2.45 × 10⁻¹⁴ on the 64- and 128-node integrals, 2.71 × 10⁻¹⁴ between integration orders and 4.16 × 10⁻¹⁴ against PyTorch (rounded upward). This verifies the magnitude of the distortion. **No tested setting demonstrates both native recall and the original ≤0.25-nat upper endpoint under genuine forced exposure.** The prior stratum-level requirements remain intact. The prototype stays limited to explicit synthetic commands with ordinary fallback.

### Cost and process

The first launcher invocation failed before model load due to a digest function name error. Its 6.562 seconds were debited from the original allowance, rounding up to seven seconds. The single native run then used 418.406 seconds of 593, for **424.968 seconds combined** and 2,974.531 worker CPU seconds in the native run. Peak sampled worker-tree RSS was 12,956,643,328 bytes (12.07 GiB) against 48 GiB. Sampling can miss short peaks and count shared pages twice. Median explicit query, single prose step and two-step chat latencies were 11.75, 5.99 and 13.09 seconds. These are functional observations, with no speed claim.

The live 61-slot bank remains 515,684 bytes, 515,765 on disk or 1,031,449 with one undo. The smoke occupied four slots per stream at most. Thirty-six separate compressed files (14,513,601 bytes) support offline review and never enter live memory. All 77 software tests passed across the PyTorch and supervisor environments, including the pre-load regression and four evidence checks. The [nine Bug2Eval controls](BUG2EVAL04.md) include two deliberate question-parser faults. Check the [provenance](PROVENANCE.md) for the exact freeze, launch correction and rollback point.

**Human review checkpoint.** Retain the explicit boundary. The unsolved question is whether a different bounded read can preserve unrelated distributions under real exposure without losing native expression. No reader changes, autonomous actions or production promotion follow from this release.

---

# Archived engineering evidence · v0.3.0

**Preservation remains HOLD.** This version adds observability and regression checks. Neither the frozen reader nor the memory write, dispatch or rollback path changed. The [registered protocol](SMOKE03.md) and [pre-run freeze](https://github.com/jacksonjp0311-gif/ENDOGEN/commit/4685633ea50244e495684a01a1aeef7e6874dd70) specify a single repeat of the v0.2 functional panel. See the [raw records](../evidence/v0.3.0/trace.jsonl), [full vector archive](../evidence/v0.3.0/vectors), [recount](../evidence/v0.3.0/summary.json) and [supervisor receipt](../evidence/v0.3.0/resource.json).

## Phase 1 · Archived output audit

The SHA-checked [v0.2 archive](../evidence/v0.2.0/trace.jsonl) supplies loss summaries, selected recall logits, donor fingerprints and displacement norms. Full prose distributions and donors were absent. We matched the hashes to their initial/other source reads and checked the arithmetic on all six observations. The maximum absolute scalar residual was below 7 × 10⁻¹⁵ nats. The older raw policy and current reader had identical first-position donor hashes and forced scores in every pair. The target-specific term is the expectation of the logit change under untouched Qwen minus the change at the observed target.

| Context, two prompts each | Base NLL | Forced NLL | Excess | KL(base ‖ forced) | Target term | Winner changes |
|---|---:|---:|---:|---:|---:|---:|
| robin / lake | 2.795243 | 3.673496 | 0.878253 | 0.809198 | 0.069056 | 1/2 |
| river / moon | 3.551495 | 5.470042 | 1.918547 | 1.840677 | 0.077870 | 2/2 |
| cloud / forest | 2.759163 | 7.001943 | 4.242780 | 3.819154 | 0.423626 | 2/2 |
| Equal context mean | 3.035301 | 5.381827 | **2.346527** | **2.156343** | **0.190184** | 5/6 |

Values in nats, rounded independently. The largest component on this panel was distribution drift. The signed target-specific term also increased loss on average. Descriptive 95% endpoints from all 27 context resamples were +0.878253 and +4.242780 nats. Three known context groups with repeated targets give little information about population uncertainty. Even the lowest group mean exceeds the 0.25-nat limit.

## Phase 2 · One fixed repeat

The native process completed normally. The application checks passed. **The registered lab rejected the run.** All 40 direct comparisons were independently recomputed from 52 deduplicated vectors (six automatic, twelve first-position forced and 22 later-position forced comparisons). Maximum scalar identity residual was 2.49 × 10⁻¹⁴ nats. The direct logits confirm the archived first-position table within the registered tolerance. The 52 files include recipient residuals and donor vectors. They contain no model weights or test-time answer lookup.

| Unrestricted arm | Exact | Correct lengths | Revised | Unchanged after revision |
|---|---:|---:|---:|---:|
| Current v0.2 reader, unchanged | 12/12 | 12/12 | 3/3 | 3/3 |
| Historical v0.1 raw | 9/12 | 12/12 | 2/3 | 2/3 |
| Historical B_gate | 12/12 | 12/12 | 3/3 | 3/3 |
| Untouched Qwen | 0/12 prefixes | Four fixed steps | 0/3 prefixes | 0/3 prefixes |

All 12 explicit hits activated. All 12 wrong-key, wrong-relation, other-stream or deleted-key probes abstained. All three rollbacks restored the original bytes. Both reset checks and six automatic prose logit comparisons had maximum error zero. Ordinary passthrough gave NLL 3.035301 before and after, no activations and zero KL. The original direct fixed-donor means remain +2.346527 nats excess and 2.156343 nats KL. There were **zero new independent contexts**. No evidence here supports more general routing or safer injection.

## Phase 3 · Stressing the later displacements

The v0.2 repair changed the second displacement on three reads in two groups. We added each original and current displacement directly to the **same** unrelated residual with no rescaling. This diagnostic does not model the frequency of accidental activation.

| Synthetic second-position donor | Raw excess | Current excess | Raw KL | Current KL |
|---|---:|---:|---:|---:|
| green! before unrelated revision | 4.979164 | 7.922353 | 1.994264 | 3.688537 |
| green! after unrelated revision | 5.018232 | 8.021843 | 2.018415 | 3.748423 |
| orange... after replacement | 6.453230 | 13.377535 | 6.178746 | 12.960516 |
| Changed only, two contexts equally weighted | 5.725964 | 10.674817 | 4.092543 | 8.339498 |
| All 11 paired probes, three contexts equally weighted | 2.818139 | 4.055920 | 1.929169 | 2.874792 |

Across the full set the old → current mean excess was 3.739904 → 5.722171 in group 0, 2.836406 → 4.567483 in group 1 and 1.878106 → 1.878106 in group 2. Every secondary exposure changed the top token in both arms. Two reads of the same exclamation mark share a binding and recipient. The changed-only means average those two first and then average equally with the ellipsis result. These descriptive stress results show increased damage on every changed example while preserving the original recall fix. They do not establish an impossibility theorem for other interfaces.

## Phase 4 · Release decision

The [registered lab](../tools/lab03.py) failed its 10⁻⁷ absolute KL quadrature tolerance on the new ellipsis displacement paired with the kitchen-window prompt. Direct KL was 12.960516342830074 nats. The 32-node integral gave 12.96051567664776, an absolute error of 6.661823 × 10⁻⁷. The [post-run review](../tools/review03.py) reproduced that discrepancy with NumPy and recomputed the integral at 64 and 128 nodes using saved logits. Errors fell to 7.28 × 10⁻¹⁴ and 2.13 × 10⁻¹⁴. This isolates the numerical integration error. The large target loss and distribution change remain present in the independently scored logits.

**Functional release HOLD. Scientific qualification HOLD.** The more accurate integration is a diagnostic only. The frozen comparator still rejects the evidence. The historical scientific gate separately requires an upper paired 95% endpoint ≤0.25 nats in every original stratum and all other registered criteria. No historical qualification campaign was run.

- 57 pre-run software checks passed across two Python environments. Seven deterministic Bug2Eval pairs detected their expected faults and passed the reference. The [two new controls](BUG2EVAL03.md) are synthetic. Three post-run tests cover vector integrity, context resampling and reproduction of the rejection.
- One worker run took 432.328 seconds wall time, 2,950.6875 process CPU seconds and 12,637,376,512 bytes sampled peak worker-tree RSS (11.77 GiB), below 600 seconds and 48 GiB. Sampling at 0.2 s may miss peaks or double-count shared pages. Median query, prose token, teach and replace durations were 12.493 s, 6.578 s, 32.1 ms and 28.5 ms.
- The 61-slot state remains 515,684 bytes. The current-only file is 515,765 bytes and a file with undo is 1,031,449 bytes. The separate offline vector archive totals 23,389,250 compressed bytes. It never enters inference.
- Retain v0.2.0 for local explicit commands and ordinary fallback with synthetic data only. Keep current work on the local review branch. Review convergence checking and later-position influence before authorizing another cycle. No tag, publication or promotion.

---

# Archived engineering evidence · v0.2.0

**Functional decision — PASS. Scientific qualification — HOLD.** The [pre-run commit](https://github.com/jacksonjp0311-gif/ENDOGEN/commit/9eba14b9580c21e9e4e6c5c20499ea59a5c8f255) fixed the [protocol](SMOKE02.md), reader and scoring criteria. We ran one CPU Qwen suite. The [raw trace](../evidence/v0.2.0/trace.jsonl), [resource receipt](../evidence/v0.2.0/resource.json) and [recount](../evidence/v0.2.0/summary.json) include every scored trial. No retry or post-run reader adjustment.

## Where the punctuation failed

The pinned tokenizer round-tripped the value ` green!` to [5983, 0] and back. Both old reads produced [5983, 220], a trailing space. These are two observations of **one binding**, before and after revising robin. At the second position the membership test succeeded, the bank-only vocabulary winner was token 0 and the structural stop fired. The first token and generated prefix agreed across the comparison. The old policy used the smaller radius proposed for a different direction. At that radius, space still beat the punctuation after combining the read with the current residual.

| Second token | Old gain | New gain | Old target − space | New target − space |
|---|---:|---:|---:|---:|
| green! before | 0.084693 | 0.121259 | −0.510555 | +1.782446 |
| green! after | 0.084765 | 0.121900 | −0.534372 | +1.781889 |
| orange... revision | 0.087180 | 0.129379 | −0.921495 | +1.733414 |

The [new rule](MATHEMATICS.md) tests competition along the applied direction. It changed only these three gains among 23 matched token positions. The same head, input residuals, recovered directions and stop policy now produce the requested punctuation. This locates the observed defect in read strength on these inputs. The reader has no punctuation list or target-dependent decision. Stronger influence elsewhere could cause harm.

## Exact sequence results

| Free-running arm | Known stream | Fresh river | Fresh cloud | Total | Revised | Unchanged after revision | Right length |
|---|---:|---:|---:|---:|---:|---:|---:|
| v0.2.0 | 4/4 | 4/4 | 4/4 | 12/12 | 3/3 | 3/3 | 12/12 |
| v0.1.0 matched | 2/4 | 3/4 | 4/4 | 9/12 | 2/3 | 2/3 | 12/12 |
| Historical B_gate | 4/4 | 4/4 | 4/4 | 12/12 | 3/3 | 3/3 | 12/12 |
| Untouched Qwen | 0/4 | 0/4 | 0/4 | 0/12 | 0/3 | 0/3 | fixed four steps |

Untouched Qwen also matched **0/12 target prefixes**. Its fixed horizon supplies no learned stop comparison. B_gate ran only as a reference. The v0.1.0 score above uses this release's fixtures. The original 6/8 result below belongs to an earlier panel.

There are two fresh contexts. The paired exact differences against v0.1.0 were +25 and 0 percentage points, mean +12.5. Enumerating the four ordered two-context resamples gives a descriptive 95% percentile range of 0 to +25 points. Against B_gate both differences were zero, and against the untouched prefix comparator both were +100 points. Two clusters cannot support a precise population estimate. Repeat questions and revisions share state.

All three streams passed byte-exact rollback. Absent key, wrong relation, cross-stream and deleted-key probes each abstained 3/3. Reopening preserved the tested records. Two reset histories matched all 248,320 reference logits and the recorded attention and convolution comparisons exactly. This covers a narrow fixed command grammar. The native run used up to four occupied slots. Capacity and transaction boundaries were tested separately on numerical fixtures.

## Preservation is still unresolved

| Six single-token prose targets | Mean NLL before | Mean NLL after | Excess | KL(base ‖ changed) | Top changes |
|---|---:|---:|---:|---:|---:|
| Automatic fallback | 3.035301 | 3.035301 | 0 | 0 | 0/6 |
| v0.1.0 forced | 3.035301 | 5.381827 | +2.346527 | 2.156343 | 5/6 |
| v0.2.0 forced | 3.035301 | 5.381827 | +2.346527 | 2.156343 | 5/6 |

Units are nats. All six automatic responses stayed inactive and matched the untouched logits. Both forced arms applied real nonzero first-position donor vectors to unrelated prompts. Their hashes match pairwise because only second-position gains changed. This comparison leaves the effect of **forcing the changed second-position vectors** unmeasured. It gives no evidence of better preservation. The prior +2.281 and current +2.347 means use different prompts. Neither clears the independent historical requirement of an upper paired 95% endpoint ≤0.25 nats in every stratum. We did not reopen that historical qualification suite.

## Cost and review checkpoint

The single 600-second, 48-GiB run finished in 394.485 seconds with 2,709 worker CPU seconds on eight threads. Sampled peak worker-tree RSS was 12,650,356,736 bytes (11.78 GiB). The supervisor samples every 0.2 seconds. Shared pages can be counted twice and short peaks missed. Median application times were 13.312 s per query, 6.253 s per prose token, 37.7 ms per teach and 33.0 ms per replace. Comparators share equal forward prefixes. No speedup is inferred. A 61-slot bank remains 515,684 bytes, or 515,765 on disk and 1,031,449 with one undo.

All 48 software checks passed across the CPU and supervisor environments. The separate synthetic IWT parity check reproduced 16 state transitions, 128 read and stop comparisons and 128 historical gain and displacement comparisons exactly. It tests the archived comparator. The new gain intentionally differs in ambiguous cases.

The [five offline regression pairs](BUG2EVAL.md) comprise a reduced historical reader failure and four injected controls. Use [reproduction instructions](REPRODUCE.md) to verify the old comparator, independent ridge oracle, active-set replacement, stopping, persistence, numerical identities and the archive. Restore tag `v0.1.0` in a separate checkout for rollback. Stop for human review. The next measured risk is distribution damage under unrelated real displacement. No automatic model update, deployment or new qualification follows.

---

# Archived engineering evidence · v0.1.0

**Research HOLD.** The console ran on the pinned local Qwen. This release establishes a runnable engineering baseline. It did not improve or qualify the historical readout. All numerical and scientific failures remain in the release.

## What ran

The [frozen protocol](SMOKE.md) and application were committed at [8a56f7b](https://github.com/jacksonjp0311-gif/ENDOGEN/commit/8a56f7b4350e682231158726379d20038d7c9fa1) before native execution. One CPU worker ran two deliberately constructed synthetic streams, four marked positive questions per stream, four unrelated prose prompts total and eight explicit negative queries. No development fitting, new training, second model or benchmark campaign. The command records use the interactive parser and dispatch. The harness reopened sessions from disk within the same process. It did not cold-restart the model.

[Raw command and output log](../evidence/smoke/trace.jsonl) · [Original resource receipt](../evidence/smoke/resource.json) · [Independent recount](../evidence/summary.json) · [Historical data](../evidence/iwt-reference.json)

### Ordered expression

| Reader | Exact | Full content prefix | Intended length | Latest | Unchanged after revision |
|---|---:|---:|---:|---:|---:|
| ENDOGEN matched raw | 6/8 | 6/8 | 8/8 | 2/2 | 1/2 |
| Historical B_gate, signed stop | 8/8 | 8/8 | 8/8 | 2/2 | 2/2 |
| Historical B_gate, structural stop | 8/8 | 8/8 | 8/8 | 2/2 | 2/2 |
| Untouched Qwen, fixed 4 emissions | 0/8 | 0/8 | 0/8 | 0/2 | 0/2 |

The untreated baseline had no learned delimiter on this marked task. Its full-prefix comparison also produced zero hits. Both historical controls used the same numerical stream as ENDOGEN. The structural B_gate comparison holds stopping fixed. It outscored raw here. There was no switch to B_gate after reviewing these cases. High recall on a tiny test does not overcome the historical preservation failure.

Repeated values `blue blue` and `red red`, shortened revisions `gold` and `black`, and both occurrences of `pink!` were exact. Both errors came from the same unchanged `green!` binding before and after revising the other fact. Qwen generated token 220 (a space) instead of 0 (exclamation mark). This failure cannot be attributed specifically to revision. Right length hid both wrong answers.

The two context-level raw-minus-B_gate exact differences were −0.50 and 0.00. The average was −0.25 and the two-cluster resampling range was [−0.50, 0.00]. Against unassisted Qwen the differences were +0.50 and +1.00. The scripts enumerate all four ordered bootstrap resamples of two contexts. The percentile range is only a sensitivity display on hand-built examples. There are no eight independent trials or population claims here.

### Reset, mutation and abstention

A fresh base forward agreed with both disabled query forwards across all 248,320 logits. Maximum discrepancies were zero for logits, attention frames and convolution frames. Ten attention and 30 delta/convolution layers were checked. The test verifies the two recorded histories. It does not prove arbitrary-context equivalence.

Both streams passed byte-for-byte rollback checks. Missing key, wrong relation, key from the other stream and deleted binding all abstained in each stream. No ordinary prose prompt activated memory. The full-bank, collision, stale-write, malformed replacement, corrupted payload, concurrent save and wrong-sign checks are **software fixtures**. The real-model smoke peaked at four active slots. This release makes no new 61-slot Qwen claim.

### Target loss and distribution distortion

All values are nats. Exact fp64 scores and donor hashes appear in the raw trace. The four targets were specified independently of the generated tokens. Automatic readings matched independent unassisted logits exactly. Forced readings received the corresponding entire positive displacement, including magnitude, on unrelated prose.

| Observed continuation | Base NLL | Automatic NLL | Forced NLL | Forced excess | KL(base ∥ forced) |
|---|---:|---:|---:|---:|---:|
| plates | 4.415016 | 4.415016 | 5.558180 | 1.143164 | 0.876627 |
| painted | 5.179189 | 5.179189 | 7.428480 | 2.249291 | 2.389072 |
| good | 2.142576 | 2.142576 | 3.024131 | 0.881555 | 1.314689 |
| door | 2.784451 | 2.784451 | 7.634180 | 4.849729 | 4.775743 |
| Mean | 3.630308 | 3.630308 | 5.911243 | 2.280935 | 2.339033 |

Mean automatic KL and excess were zero. Forced top-1 changed 4/4 times. The two context-mean excesses were 1.696227 and 2.865642. Maximum absolute error in the loss identity was 1.25 × 10⁻¹⁴ or less. Maximum absolute quadrature discrepancy was 1.141 × 10⁻⁹ or less. The small fixture checks use more quadrature nodes. See [derivations](MATHEMATICS.md).

**Historical gate remains failed.** The v3.3 raw arm had forced upper 95% limits of 6.581, 6.446, 2.590 and 2.506 nats across A/201, A/202, B/201 and B/202. All exceed 0.25 nats. Automatic fallback is an explicit application policy. Neither these four new prompts nor the absence of automatic activation can qualify the forced test.

### Resource observations and monitoring failure

| Quantity | Measurement |
|---|---:|
| Supervisor wall time / ceiling | 298.078 s / 600 s |
| Worker CPU time | 2,085.094 s |
| Threads | 8 |
| Hash check, model, tokenizer and metric setup | 50.985 s |
| Median teach / replace | 0.034 / 0.031 s |
| Median complete query | 12.069 s |
| Median ordinary one-token completion | 5.649 s |
| Active stream / disk with undo | 515,684 / 1,031,449 bytes |
| Worker peak RSS | **Unknown** |

The original receipt reports 5,042,176 bytes for a Windows virtual-environment launcher. That value excludes the PyTorch child. The 48 GiB memory limit was **not verified**. The release supervisor samples the process tree and stops its workers at the cap. A separate synthetic wrapper plus 80 MiB child tripped a 64 MiB test limit. This fixes the monitor for subsequent tests without backfilling a peak or rerunning Qwen. Tree sums can double-count shared pages. Sampling can miss short peaks.

### Engineering changes and rollback

1. Ported the active state and matched raw reader without touching IWT. An early parity check exposed fp32 reduction-order drift up to 2.38 × 10⁻⁷. Restoring the original tensor materialization gave bitwise equality for 16 transitions and 128 read, stop, gain and displacement comparisons across seeds 201 and 202. These are synthetic fixtures.
2. Added the explicit command boundary, atomic per-stream undo and current-only decoder. Failed early flow fixtures used a mock vocabulary smaller than the protocol markers. Correcting that fixture allowed the actual parser to run. No scoring or targeting rule changed.
3. Froze the software and ran the sole native smoke. Retained the punctuation failure, the historical reader advantage and observed distortion. No after-the-fact reader optimization.
4. Corrected only the supervisor's resource sampling after the run. The release preserves the original receipt. To reproduce the original program use the pinned implementation commit in a separate checkout. Prefer the corrected monitor for future approved work.

**Next checkpoint.** Review the two punctuation observations and the preservation tradeoff before any new experiment. Production promotion and a definitive white paper remain pending broader independent qualification.
