# What the first write revealed

**Historical, enrolled diagnostic only.** This audit concerns [IWT v1.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/RESULTS.md) at commit `ac96b39b1ef915cc5f0f3be68c625842a70d141a`. It measures how two fixed readers recognized cues in the same first sparse deposit. It supplies no native-generation, retention, compression or ENDOGEN qualification result.

## Evidence and assumptions

[Raw writer traces](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/writer_predictions.jsonl) contain the 32-way winner in field `c`. We compared that winner with the cue at position three of each four-token history in the [frozen inputs](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/panels.json). The [calibration receipt](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/calibration.json) identifies distinct readers for the flattened capped deposit (`deposit`, 131,072 coordinates) and normalized sum over slots (`pooled_direction`, 2,048 coordinates). Both use two labeled prototype contexts and a third calibration context for **all** alternatives. The archive supplies winners and checks, without enough information to reconstruct every activation or rival score.

Within each replication and domain the 32 classes occur once each. The unseen panel used IDs 16384–16415 in A and 16416–16447 in B. Familiar IDs 0–31 repeat in A and B. Thus 64 distinct unseen identities entered two separate 32-way decisions. Conditioning on the replication preserves the appropriate 5-bit prior and chance accuracy 1/32. Pooling as a single 64-way decoder would add an unjustified bit. The [original design](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/INPUTS.md) kept reference neutrals separate from evaluation. “Unseen” refers to the earlier experimental inventory. It does not imply zero-shot decoding or absence from Qwen pretraining.

| Unseen panel | Twin contexts | Flattened exact | Normalized sum exact | Paired gain in percentage points |
|---|---:|---:|---:|---:|
| A | 16 | 4/32 | 30/32 | 81.25 |
| B | 16 | 5/32 | 31/32 | 81.25 |
| A and B | 32 | 9/64 | 61/64 | 81.25 |

The sum reader scored 0/64 after reciprocal swapping and 2/64 on zeros. The flattened reader scored 2/64 on each control. Familiar own-state results were 46/64 and 3/64, respectively. The [historical two-choice gain](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/RESULTS.md) uses a different endpoint from these exact 32-way differences.

## Conditional Fano calculation

Fix a domain. Let $Y$ be the cue, $Z$ the measured representation, $R$ the replication and its fixed enrolled reader, and $e$ its mean error probability. Given $R$ and $Z$ the prediction is determined. A correct prediction identifies the class. An error leaves at most 31 choices. Conditioning on the binary error indicator gives

$$
H(Y\mid Z,R) \le h_2(e)+e\log_2 31,
\qquad I(Y;Z\mid R)\ge 5-h_2(e)-e\log_2 31.
$$

Here $h_2(e)=-e\log_2 e-(1-e)\log_2(1-e)$ with $0\log_2 0=0$. The right side uses pooled error conditional on the panel definition. Averaging separate replication bounds is also valid and can be slightly tighter by concavity. We report the pooled-error convention.

| Reader | Observed error | Empirical plug-in, bits | Context accuracy interval | Fixed-prior sensitivity, bits |
|---|---:|---:|---:|---:|
| Normalized sum | 3/64 | 4.494801 | 89.0625–100% | 3.9601–5.0000 |
| Flattened | 55/64 | 0.156614 | 6.2500–23.4375% | 0.0182–0.4214 |

The empirical plug-in is conditional on this finite, balanced design. Neither value estimates the full mutual information. In particular, a weak lower bound from the flattened probe cannot show that the deposit has lost cue identity. The slot sum is a deterministic function of the same deposit. Its better decoder also supplies a lower bound for the information accessible in the original deposit, conditional on the same enrollment.

## Uncertainty and replay

Each context contributes both twin lanes together. For each replication we resample 16 contexts with replacement, keeping both readers paired, then combine the two strata with equal weight. Integer convolution computes the entire empirical bootstrap distribution and its 2.5th and 97.5th percentiles without Monte Carlo noise. The 32-way paired gain interval is **70.3125 to 90.625 percentage points**. This additional descriptive analysis is separate from the [original protocol](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/PROTOCOL.md).

Only 16 contexts per replication and one evaluation example per class are available. The resampled labels can be imbalanced. We transform the accuracy interval under the **fixed original uniform prior** as a sensitivity display, including the minimum at chance if crossed. These ranges provide no population information guarantee. They omit uncertainty from new alphabets, new reference draws, model changes and task shifts.

Run from ENDOGEN with a local IWT checkout containing the [pinned archive](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/ac96b39b1ef915cc5f0f3be68c625842a70d141a/evidence/first_writer_v1_3/archive_sha256.json). The v3.3 checkout contains the identical v1.3 inputs.

```sh
python -B tools/information.py /path/to/interior-web-transformer
python -B -m unittest discover -s tests -p test_information.py
```

[Recount code](../tools/information.py) checks the archive manifest, input hashes, enrollment, candidate identities, matched histories and reciprocal donors before comparing the [published receipt](../evidence/information.json). Add `--print-json` to print the full calculation. Only Python's standard library is required.
