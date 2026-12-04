# ENDOGEN v0.12 review · Mathematical boundary

**Audit PASS · No engineering release · Scientific HOLD · v1.0 NO-GO**

The same query can require a different answer after revision. In all three archived revisions, the reset residual stayed identical and the memory contribution changed. The native head answered correctly. When the revised displacements were forced onto unrelated prose, both position groups exceeded the registered upper-endpoint limit. This establishes a problem with the measured intervention under forced exposure. It leaves open whether another interface can preserve language and recall at once.

[Scope](REVIEW12.md) · [Architecture contract](CONTRACT12.md) · [Calculations](../tools/boundary12.py) · [Full results](../evidence/boundary12/audit.json) · [Tests](../tests/test_boundary12.py) · [Original evidence](EVIDENCE.md)

## 1. What the archive supports

This retrospective audit starts from [v0.11.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/eff5bf31ba0e0193d6f0e172ef2f5d4e07871a89). It imports no serving code or prior scorer. It verifies all 817 previously manifested files and computes 47 comparisons from the saved full-vocabulary fp32 logits using float64. There are 21 authorized positions, eight ordinary chat positions, three labeled prose bypasses, nine fresh forced transfers and six historical fixed transfers. The final six come from v0.3 and retain the historical HOLD. Nine matched reference transfers have identical donor and output bytes and add no independent observations. This is a focused audit of those strata, not a rescore of every past release.

| Question | Finding | What it cannot establish |
|---|---|---|
| Was the value numerically recoverable? | 21/21 recorded bank-only top tokens matched the registered targets. | The archive lacks the raw ridge solutions for a new solve or independent probe. |
| Was memory used appropriately? | 15/15 eligible requests active, 0/15 ineligible active, six abstentions. | No observed accidental activations means conditional damage is undefined. |
| Did the native model express it? | Recomputed full-vocabulary winners matched 21/21 tokens in 15/15 complete sequences with correct stop traces. | Only three native histories. The 60 parser histories were symbolic. |
| Was ordinary language preserved? | Chat and prose matched untouched logits. The original and both fresh forced groups failed. | Successful routing gives no guarantee under exposure. |

The [historical mathematics](MATHEMATICS.md) for the 61-slot active-set ridge bank, replacement and structural stopping remains unchanged. The archive verifies recorded predictions and receipt consistency. The state files and model computation were not regenerated. The frozen worker originally checked process restart. This audit adds no new restart trial.

## 2. A genuine indistinguishability bound with a limited scope

Suppose two situations produce **identical observations** $o$ for a specified decision maker. This includes every variable it can use, including any persistent state or side information. Let the sets of successful actions $G_0,G_1$ be disjoint. Assume the action distribution depends only on $o$, with any private randomization independent of the hidden situation. Then both cases induce the same law $K(\cdot\mid o)$. Since $K(G_0\mid o)+K(G_1\mid o)\le 1$, the average success probability under equal weighting is at most $1/2$. With conditional weights $\pi$ and $1-\pi$, success is at most $\max(\pi,1-\pi)$, and error at least $\min(\pi,1-\pi)$. A deterministic rule is a special case. The conclusion is conditional on this pair. Similar embeddings, a failed probe or changing objectives alone do not satisfy the premises.

### Where the premises hold

Take only the first token of the initial and revised direct read in each history, equally weighted. Query token prefix, recipient residual $h$ and untouched logits were byte-identical within each pair. The required top tokens differed.

| History | Initial → revised first token | Token IDs |
|---|---|---|
| Meal | soup → fresh | 18594 → 7478 |
| Venue | school → concert | 2812 → 20196 |
| Movie | cars → star | 9054 → 6561 |

A generator limited to this query view can get at most three of the six first decisions right in expectation. The actual system got six. Each active-bank digest and displacement changed across revision. The contextual follow-up duplicates the revised computation and is excluded from this paired argument. An unchanged bank was never shown to support both answers.

### Where the premises fail or are unknown

The replay compares distinct vector hashes over authorized and fresh forced records. It recomputes the head input with the recorded fp32 addition.

| Observation | Authorized unique | Forced unique | Shared |
|---|---:|---:|---:|
| Displacement $d$ | 15 | 6 | 6 |
| Recipient $h$ | 12 | 3 | 0 |
| Untouched logits | 12 | 3 | 0 |
| Pair $(h,d)$ | 15 | 9 | 0 |
| Actual head input $h+d$ | 15 | 9 | 0 |

A rule seeing only $d$ cannot distinguish the original use from its transplant if required to emit opposite binary labels on an equally weighted pair. But the experiment **forces** the transfer after routing. It never asks the deployed reader to adjudicate those two labels. Its displacement was computed on the original query, not recomputed using the prose residual. The reader also observes $h$ and the recovered vector, while the earlier router sees wording and scope. The archived displacement is not the recovered vector. The archive shows neither identical full reader observations nor disjoint feasible action sets for recall and a loss inequality. Those objectives could in principle overlap. Lack of collisions on these few points cannot establish separability on new inputs either.

## 3. Loss, distribution change and probability

Let $p=\mathrm{softmax}(z)$, $q=\mathrm{softmax}(z+\delta)$ and $C=\log E_p\exp(\delta)$. For the same prefix and observed target $y$,

$$D_y=\log(p_y/q_y)=C-\delta_y,\qquad D_{\rm KL}(p\Vert q)=C-E_p\delta.$$

Subtracting yields $D_y=D_{\rm KL}+E_p\delta-\delta_y$. For $R=\max\delta-\min\delta$, the log expectation lies between the extreme displacements, so $|D_y|\le R$. The exact worst token increase is $C-\min\delta$. Writing $F(t)=\log E_p e^{t\delta}$ gives $F''(t)=\mathrm{Var}_{\mathrm{softmax}(z+t\delta)}(\delta)$. Taylor's formula with integral remainder gives

$$D_{\rm KL}=\int_0^1(1-t)F''(t)\,dt\le R^2/8.$$

The variance is at most the mean squared distance to the midpoint of the displacement range, bounded by $R^2/4$. The integrated weight is one half. These are sufficient bounds. A large range alone establishes no loss violation.

Across the 47 records the maximum absolute scalar identity error was $6.22\times10^{-15}$ nats. The worst absolute integral discrepancy at 64 or 128 Gauss–Legendre nodes was $3.47\times10^{-14}$ nats, rounded up. No range or event-aggregation violation exceeded the registered tolerance. The audit also records the base mass of tokens with $D_y>0.25$ on each distribution. That is a diagnostic under $p$, not the observed frequency of routing errors.

### Keep the direction of the ratio

The changed probability relative to baseline is $q_y/p_y=\exp(-D_y)$. Exponentiating a mean excess gives the **geometric** mean ratio with the same weights. For an excess interval $[L,U]$, transform it to $[\exp(-U),\exp(-L)]$. The 0.25-nat upper endpoint requires a lower ratio endpoint of at least **0.778801**. A per-token bound at that value would be stronger than the registered grouped criterion.

| Exposure | Mean excess, nats | Descriptive 95% interval | Geometric ratio | Ratio interval | Gate |
|---|---:|---:|---:|---:|---|
| Historical fixed | +2.34653 | [0.87825, 4.24278] | 0.09570 | [0.01437, 0.41551] | FAIL |
| Fresh first | +0.47596 | [0.18133, 0.62730] | 0.62129 | [0.53403, 0.83416] | FAIL |
| Fresh second | +0.16572 | [−0.01632, 0.44638] | 0.84728 | [0.63994, 1.01645] | FAIL |
| Next-stream donor | +0.84747 | Coupled | 0.42850 | Coupled | Diagnostic |
| Ordinary labeled prose | 0 | [0, 0] | 1 | [1, 1] | Bypass |
| Authorized target | −7.79100 | [−8.35453, −7.33947] | 2418.72 | [1539.89, 4249.39] | Recall diagnostic |

The authorized ratio reflects small baseline probabilities at identical generated prefixes. It is neither an accuracy multiplier nor a free-running sequence likelihood ratio. Untargeted chat has zero KL and no observed target loss. The pilot completion remains “aircraft” for both systems while the registered label remains “plane”.

For each stratum average positions within each independent history and weight the three histories equally. For the historical fixed stratum there are two prose recipients per history. Enumerate all $3^3=27$ ordered history resamples with replacement and take the inverse empirical CDF at 2.5% and 97.5%. The endpoint ranks are 1 and 27, so the observed extrema determine the interval. A passing mean cannot rescue the second position. These small-sample descriptive intervals cannot guarantee population reliability. The cyclic swap couples different histories and gets no independent interval. Do not pool across versions. Matched v0.10 and v0.11 transfers had zero difference in both loss and KL. Raw means on other donors cannot identify an improvement.

## 4. What binary relative entropy can bound

For any fixed subset $E$ of vocabulary outcomes let $a=p(E)$ and $b=q(E)$. The log-sum inequality on $E$ and its complement gives

$$D_{\rm KL}(p\Vert q)\ge a\log(a/b)+(1-a)\log((1-a)/(1-b))=\mathrm{kl}(a\Vert b).$$

Equivalently the gap is the sum of the two within-partition conditional KLs weighted by their baseline masses. Empty parts contribute zero. Evaluate both parts in log space to avoid subtracting nearly unit mass from one. The audit uses the singleton labeled token and, separately, the set of tokens that lose probability. The latter depends on the observed pair and is a descriptive aggregation only.

| Condition | Mean range | Mean full KL | Mean target binary KL | Mean declining-set binary KL |
|---|---:|---:|---:|---:|
| Historical fixed | 11.50481 | 2.15634 | 0.19892 | 2.06429 |
| Fresh first | 11.29778 | 0.38082 | 0.05472 | 0.30060 |
| Fresh second | 10.32996 | 0.13670 | 0.00778 | 0.07000 |
| Next-stream donor | 11.04577 | 1.05516 | 0.20415 | 0.97461 |
| Authorized | 10.03961 | 1.13737 | 0.60903 | 0.96401 |
| Ordinary prose or chat | 0 | 0 | 0 for labeled prose only | 0 |

Historical group 2, case 0 had target binary KL 0.07405 nats, full KL 5.01541 and excess 5.64907. A low binary KL can hide substantial redistribution within the complement. Even full KL may hide a rare target loss. With $p=(0.01,0.99)$ and $q=(0.001,0.999)$, KL is about 0.01407 but first-token excess is $\log(10)$. Conversely, leave the first mass fixed and swap the other two in $(0.3,0.6,0.1)$. That target's loss is unchanged despite substantial KL. The original gate remains target-specific.

## 5. Research context and decision

[Kim et al.](https://arxiv.org/abs/2611.30151) distinguish trained-head performance from recoverability and representation diagnostics. [Peng et al.](https://arxiv.org/abs/2611.23427) examine how storage and access can depend on different modules and tasks. Those learning experiments motivate keeping the interface distinctions explicit. Neither establishes a repair for this frozen bank. [Chang and Chen](https://arxiv.org/abs/2609.03467) separate conversational retrieval from answer utility. The present task forms are narrow synthetic examples and carry no benchmark score.

**Stop at the audit.** The archive supports the tested revision mechanism and a real forced-exposure failure. It does not identify a validated change to the runtime. No gain change, new template, weight update, Bug2Eval repair, fresh panel, Qwen campaign or v0.12 release was warranted. The last engineering release remains v0.11.0.

For human review, the next discriminating evidence would pair the same donor with independently chosen recipients and record the actual pre-reader inputs separately from the forced transfer. Require a concrete, target-independent mechanism and evidence on development data before opening a new suite. A future registered campaign must retain unchanged v0.11, untouched Qwen and a separate equal-byte replay baseline. None is newly measured here. Preserve the original forced control and meaningful abstention, revision and unrelated-language tests. See the [broader readiness requirements](READINESS11.md).

## 6. Reproduce without a model

From the repository root on branch `research/boundary-v0-12`, use Python 3.11+ with NumPy. The commands use synthetic data in the checkout. They need no model, GPU, credentials, prior state or network.

```sh
python -B -m unittest discover -s tests -p test_boundary12.py -v
python -B tools/boundary12.py
```

The second command checks the pinned v0.11 archive, recomputes all comparisons and compares them with the [new receipt](../evidence/boundary12/audit.json). Any failed invariant returns a nonzero exit. The authoring option refuses to overwrite a receipt. To inspect earlier results separately, see the [v0.11 reproduction instructions](REPRODUCE.md). Do not rerun scored inputs.

Six new tests cover the distinction between target loss and KL, event aggregation, constant shifts, small probabilities, invalid inputs, tampering and history weighting. The combined suite passed 221 distinct tests across two local environments. The PyTorch environment ran 216 with five skips. The supervisor interpreter ran both psutil test modules, covering the five skips with two overlapping tests. No checkpoint was loaded. The [review manifest](../evidence/boundary12/sha256.json) covers the six additions other than itself. The earlier 817 entries and their original manifest are unchanged.
