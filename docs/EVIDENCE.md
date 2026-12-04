# Engineering evidence ledger · v0.1.0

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
