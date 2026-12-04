# Engineering evidence ledger · v0.3.0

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
