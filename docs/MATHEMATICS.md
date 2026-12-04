# ENDOGEN v0.11.0 · Mathematical continuity

## v0.11 · What a failure-free panel can establish

Write $X_i=1$ if **any** registered operation fails in history $i$. Under independent representative sampling with common failure probability $\pi$, $P(\sum X_i=0)=(1-\pi)^n$. Inverting that event gives the exact one-sided 95% upper endpoint for zero observed failures,

$$\pi_U=1-0.05^{1/n}=-\operatorname{expm1}(\log(0.05)/n).$$

For 60 histories this is 4.8703%. For three it is 63.1597%. These are conditional calculations. The deliberately composed parser examples share grammar and the native examples share an installation, reader and schedule. Representativeness is unknown. Neither 1,380 parser turns nor 15 native answers supplies that many independent trials. Do not pool the two studies. Even with perfect outcomes, demonstrating a 1% upper bound under those assumptions would require at least 299 independent representative histories. This illustration sets no new release gate.

### Four distinct measurements

For each observed prefix, use full-vocabulary logits $z,z'$ with $\delta=z'-z$, $p=\mathrm{softmax}(z)$, $q=\mathrm{softmax}(z')$ and $R=\max\delta-\min\delta$. For $C=\log E_p e^\delta$, subtract log softmax normalizers to obtain

$$\Delta\mathrm{NLL}_y=C-\delta_y,\qquad D_{\mathrm{KL}}(p\Vert q)=C-E_p\delta.$$

The log expectation lies between the extrema of the displacement. Hence $\Delta\mathrm{NLL}_y\le R$. For $F(t)=\log E_p e^{t\delta}$ the second derivative is the tilted variance. Integrating twice gives $D_{\mathrm{KL}}=\int_0^1(1-t)F''(t)\,dt\le R^2/8$, since a variable on an interval of length $R$ has variance at most $R^2/4$. A constant shift changes neither distribution nor loss. Large $R$ alone does not prove a failure. See [numerical policy](BOUNDS07.md) and [replay](../tools/replay11.py).

| Condition | Estimand |
|---|---|
| Ordinary bypass | Apply matched untouched Qwen to the same chat or prose prefix. Chat has no observed target. Only prose supports target loss. |
| Authorized use | Compare the changed vocabulary head with the unmodified head at the same actual query prefix. A negative excess means a better target probability there. A high KL can coexist with good recall. |
| Accidental activation | Count ineligible decisions with nonzero displacement. Estimate conditional damage only if labeled recipients were exposed. No observed event leaves that conditional mean undefined. |
| Forced exposure | Inject a recorded nonzero donor after normal generation. Check recipient, base, donor, prefix and target before comparing versions. Keep the six original pairs and their uncertainty rule separate from fresh paired transfers. |

Reduce dependent positions to one average per history. For the two fresh local positions, test the upper endpoint of the paired history interval against **0.25 nats** separately. Keep the cross-stream exchange descriptive because recipient and source histories are coupled. The matched contrast tests version drift. A zero version contrast can occur when both readers violate preservation by the same amount. The ridge solution, explicit replacement and structural stopping derivations below apply unchanged.

## v0.10 · Exposure pairs, error cost and independent units

For one actual prefix let \(p=\mathrm{softmax}(z)\), \(q=\mathrm{softmax}(z+\delta)\), \(C=\log E_p e^\delta\) and \(R=\max\delta-\min\delta\). Taking the log probability ratio and then averaging under the original distribution gives

\[
D_y=\Delta\mathrm{NLL}_y=C-\delta_y\le R,\qquad
\mathrm{KL}(p\Vert q)=C-E_p[\delta]\le R^2/8.
\]

The first inequality follows from \(C\le\max\delta\). The second follows by integrating the tilted log-partition curvature, bounded by \(R^2/4\), against \(1-t\) on the unit interval. See the [proof and numerical checks](BOUNDS07.md). Both are sufficient bounds. Their size alone cannot determine the 0.25-nat empirical gate. Authorized reads compare the actual head with the base head on each identical generated prefix.

With \(E=\{A=1,S=0\}\), activation means a real nonzero memory displacement. For integrable loss on the **same targeted requests**, \(E[1_E D]=P(E)E[D\mid E]\) whenever \(P(E)>0\). On identical bypass logits the contribution is zero. If no false activation occurs, the conditional mean and worst are undefined. Report the mean and maximum over the observed contributions including bypass zeros. Do not combine an unrelated routing rate with an experimentally injected loss. [Definitions and limitations](RELEVANCE09.md).

Each matched intervention holds recipient residual, base logits, donor vector and target fixed. [Pair checks](../tools/paired10.py) require equal hashes and token IDs before subtracting loss or KL. The reference read runs its own unrestricted generation on the same numerical snapshot. Both arms then apply their displacements to the very same recipient. Zero paired differences mean no measured improvement. Replaying an old archive only verifies its arithmetic. Comparing v0.9 means on different donors cannot identify an effect of validation.

Reduce each metric to one number per history, subtract matched arms **within** a history, then enumerate all \(3^3=27\) ordered resamples of the three independent histories. The inverse empirical CDF at 2.5% and 97.5% gives the first and last ordered means. Degenerate intervals for perfect validation offer no evidence of perfect population behavior. Cyclic donor exchanges couple histories, so show their individual costs and worst value without an independent interval. The original fixed-donor stratum retains its own three-history rule. Precision, recall, abstention, display quality, exact generation, bank-only head accuracy and structural stops are separate measurements.

The transient check looks at the existence and numerical validity of each enrolled position before reusing the unchanged ridge solve and structural order. It contains certain invalid operations without changing any equation for a valid value. The reader, regularizer, final normalization and vocabulary head are unchanged.

## v0.9 · Activation, successful expression and exposure cost

The [relevance analysis](RELEVANCE09.md) defines the indicator identity, sample units, zero-event case and limits of a same-prefix comparison. The routing rule changes the request sent to the existing reader. For a matched direct and contextual request, verify equality of the actual prefix, recipient, displacement and full vocabulary logits at every generated token. A matching vector digest verifies equality for that observed pair only. The presentation label is separate from the native value.

The [recount](../tools/replay09.py) checks the logit range and both distribution identities on the observed intervention at each prefix. Clarifications and abstentions have no token loss. Untargeted chat admits distribution comparisons only. Targeted prose permits signed excess loss. Exchange of donors between the two synthetic histories is an offline sensitivity check and cannot estimate the prevalence of a real error. All numerical bank equations, the conditioning checks and structural stopping documented below remain in force.

## v0.8 · What changes at a conversational turn

Scope maps a supported question to the same key and relation as the explicit query. For an admitted ordinal, the unchanged numerical read is
\(V\,\mathrm{solve}(U^\top U+0.25 I,U^\top q_{addr})\).
A changed natural phrase can affect the route or parsed fields. It cannot adjust the reader gain. The retained formulas, dimensions and conditioning checks below apply to each stream independently.

Let \(p=\mathrm{softmax}(z)\), \(q=\mathrm{softmax}(z+\delta)\), \(C=\log E_p[e^\delta]\) and \(R=\max\delta-\min\delta\). The log probability ratio at token \(y\) is \(C-\delta_y\), hence

\[
\Delta\mathrm{NLL}_y=C-\delta_y\le R,\qquad
\mathrm{KL}(p\Vert q)=C-E_p[\delta]\le R^2/8.
\]

The [full derivation](BOUNDS07.md) gives the variance integral and sufficient bounds. The [audit](../tools/replay08.py) uses saved float32 vectors, float64 log probabilities, independent partition sums and two quadrature orders. The signed target effect can be negative even with substantial forward KL. A large range alone cannot establish a failure of the empirical preservation test.

- For recall, compare the displaced and original head on the **same** residual after each actual prefix. The comparison at position two is conditional on position one. A no-memory rollout could follow a different path.
- For chat, compare every generated prefix against an independent untouched forward. No designated target exists. For prose the target is fixed in the protocol. Non-generating decisions have no logits or KL.
- For simulated incorrect activation, exchange the two revised first-position displacements offline. These counterfactuals share donors and recipients. They supply two observations without independent replication. The genuine fixed-donor gate is computed separately.
- Average within each independent stream before resampling the two streams. The four ordered draws give only the observed minimum and maximum as percentile endpoints. They carry very little information about generalization. Retain the original forced upper endpoint requirement of 0.25 nats per stratum.

The equations below describe the pinned implementation. [Lineage](LINEAGE.md) links each research stage to the original sources. [Provenance](PROVENANCE.md) maps code files to those sources. Results from IWT and this local smoke have different scopes.

## v0.7 · Sufficient range bounds

The [derivation and counterexample](BOUNDS07.md) cover both the signed loss identity and the exact variance integral. Let R be the largest logit change minus the smallest. Every token's excess loss is bounded by R. Forward KL is bounded by R²/8. A common shift gives R = 0. The worst token increase is the log partition change minus the smallest logit change. Checking this exact quantity can give a much tighter answer than the range.

The v0.7 recount compares two implementations of log partition, forward KL and centered path variance. It reports target-specific loss only where a target was registered. In chat, the distributional check covers every generated step, including a genuine end marker. It cannot rate semantic quality. The range is diagnostic only. Exceeding a sufficient threshold does not show that an observed loss exceeds the ceiling. Direct forced exposure measurements determine that decision.

## v0.6 matched prefixes and preservation

For each chat comparison the deployed branch and the control start from the same fixed tokenization. Each advances using its own greedy winner. Compare each pair of full-vocabulary distributions, maximum absolute logit difference, and both token sequences. Empty comparisons are invalid. A real end marker can end a sequence early. There is no designated chat target, so the chat metric is KL only. Agreement on two steps does not measure helpfulness.

For unmarked prose there is a designated next token y. With δ equal to the change in logits, the excess loss is KL(p‖q) + Eₚ[δ] − δᵧ. The independent replay scores the automatic path and the same recipient plus each recorded memory displacement. It checks the source and applied displacement norms, scores all saved logits, and rechecks the exact path identity with both quadrature orders. The metric is in nats. A small or zero automatic effect cannot establish the fixed-donor preservation guarantee.

The v0.6 [protocol](PROTOCOL06.md) separates first-position, second-position and revised second-position forced strata. For a stratum with one value per stream, the equally weighted two-stream bootstrap has four ordered draws. The descriptive 95% endpoints are the two observed extrema. These are fragile summaries and cannot support a generalization claim. No older attempt contributes additional independent streams.

## v0.5 checks on state and expression

The [invariant tests](../tests/test_invariants05.py) use nearly parallel addresses as well as replacement, rejected growth, isolation and rollback. For unit columns of U, the largest eigenvalue of UᵀU is at most its trace N, and its smallest is nonnegative. The regularized dual therefore satisfies κ₂(UᵀU + 0.25 I) ≤ 1 + 4N ≤ 245 at N ≤ 61. The test allows rounding of the stored fp32 columns, compares conditioning with an independent singular-value calculation and checks the deployed read against a fresh primal solution. Regularization bounds conditioning. It cannot ensure that similar addresses recover distinct values. Preserving unrelated columns also does not guarantee identical predictions after a neighboring column changes.

For each ordinal, let b denote the unrestricted winner from the recovered vector alone and a the actual winner after blending with Qwen's fresh prefix residual. Compare both with y only in the offline recount. If b = y but a ≠ y, the native blend disagrees with the correct diagnostic. If both miss, the probe leaves the cause unresolved. If a = y and b ≠ y, the native computation succeeded despite that diagnostic. A successful solve or a correct stop by itself says nothing about token correctness.

The [frozen protocol](PROTOCOL05.md) retains the v0.4 numerical policy and the original 0.25-nat forced-loss criterion. A zero displacement gives exactly zero KL and zero target term for the automatic control. The forced arms use measured nonzero displacements. Results are averaged within each stream before taking equal weights over the two streams. The four ordered bootstrap resamples can only yield the lower stream mean, the pooled mean twice and the higher stream mean. Reported endpoints are descriptive and have no reliable population coverage at this size.

## v0.4 prospective check and feasibility

For $d=z'-z$ and $p=\mathrm{softmax}(z)$, the [new precision check](../tools/precision04.py) uses two distinct expressions for the same base-to-changed divergence. One sums $p_i(\log p_i-\log q_i)$ using separately normalized vectors. A second forms

$$
K=\log E_p[\exp(d-c)]-E_p[d-c],
$$

where $c$ is the shift at the largest base logit. It computes the partition difference independently by log-add-exp reduction. The choice of $c$ cancels exactly. Float64 avoids subtracting large fp32 scores in the probability calculations. Neither expression integrates a path or selects an answer. The two direct estimates and the signed loss identity must agree within $10^{-10}$ nats. Scores also face separate checks against the original PyTorch measurements.

For $f(t)=\log\sum_i\exp(z_i+t d_i)$, $f'(t)=E_{p_t}d$ and $f''(t)=\mathrm{Var}_{p_t}(d)$. Integrating twice recovers $K=\int_0^1(1-t) f''(t)\,dt$ exactly. The lab evaluates the variance with centered deviations. It requires **both** 64- and 128-node estimates to agree with the direct KL and each other within the original $10^{-7}$ absolute tolerance. Quadrature remains an approximation. In particular two estimates can miss the same narrow transition, which is why a direct reference is required. The prospective rule does not reinterpret the v0.3 result below.

### Does any measured setting meet both objectives?

The demonstrated operating scope is an explicit authorized query plus a separate untouched fallback. Full recall and unchanged automatic prose logits can coexist on these fixtures. Under forced first-position exposure the two measured policies had identical donors and mean loss +2.346527 nats on the v0.3 panel. The observed second-position tradeoff is local to two represented groups for the three changed donors. Neither policy has demonstrated the original joint criterion. There is no search over gains and no inference about every possible displacement.

A sufficient obstruction exists in a special two-class example. Suppose an identical residual, head and displacement must both move the winner away from a prose target with base mass $p_t$ and preserve that target. Strict victory for its rival implies $q_t<1/2$, hence $\Delta\mathrm{NLL}_t>\log(2p_t)$. With $p_t=0.8$ this exceeds 0.47 nats. A tie cannot establish a strict win. This is a pointwise counterexample, whereas the registered gate uses a paired uncertainty endpoint. Real donors and recipients need not start at the same residual. For example, adding $(0,2)$ to $(1,0)$ flips the recall winner while adding the same shift to $(8,0)$ barely changes the first token's loss. Both cases are [synthetic tests](../tests/test_panel04.py). Neither establishes feasibility or impossibility for all native Qwen queries.

## What the preservation audit measures

Use the **base-to-changed** divergence. With natural log partition $A(z)=\log\sum_j e^{z_j}$, $p=\mathrm{softmax}(z)$, $q=\mathrm{softmax}(z+\delta)$,

$$
\mathrm{KL}(p\Vert q)=A(z+\delta)-A(z)-\langle p,\delta\rangle,\qquad
\Delta\mathrm{NLL}_y=A(z+\delta)-A(z)-\delta_y.
$$

Subtracting gives the signed correction $T_y=\langle p,\delta\rangle-\delta_y$. Its expectation under $y\sim p$ is zero. Our hand-specified benign targets need not follow $p$. This term can have either sign, and a small or negative observed loss change can coexist with substantial KL. In the v0.2 receipts the mean expected displacement was 0.356015015711, while the mean observed displacement was 0.165831406911. The full-precision means give $2.156342948692+0.190183608800\approx2.346526557491$ nats after rounding. Each context contributes two prompts, so the primary prompt and context means coincide. Later-token probes have unequal counts and use within-context means first.

**Identifiability.** A digest and a norm can check recorded pairing. Neither reconstructs a vector. The v0.2 audit checks the identities between reported scalars and recovers the margins of recorded competitors. The v0.3 lab independently recomputes both distributions from complete synthetic prose logits using float64 log-sum-exp. The test also checks sender bytes and $\| \mathrm{fl}_{32}(h+d)-h\|_2$ against the receipt. Reproducing the map from residual to logits still requires the frozen local head. The reader's 0.30 relative displacement cap gives no 0.25-nat guarantee.

**Limits of a local constraint.** Softmax is unchanged exactly when all logit differences are equal, since all pairwise log odds then agree. Protecting one output row is insufficient. For the identity head, $h=(1,0)$ and $d=(0,3)$, the first logit is unchanged but the second takes the lead. Even a perturbation invisible to one pre-normalization projection can change the RMS denominator. Separately, moving logits from $(1,0)$ to $(7,0)$ preserves the winner while moving probability away from the second token. The [finite fixtures](../tests/test_preservation03.py) check these counterexamples and common-shift invariance. They demonstrate limits of specific measurements. They cannot prove that all bounded readers fail or that any particular repair works.

### Numerical review limit

A fixed Gauss–Legendre node count approximates the integral below. It supplies no uniform accuracy certificate across arbitrary logit shifts. One second-position stress case exceeded the registered absolute error of $10^{-7}$ at 32 nodes. The [post-run review](EVIDENCE.md) uses the direct log-probability expression as the reference and recomputes the same path integral at 32, 64 and 128 nodes. The latter two are retrospective diagnostics. Their agreement does not alter the original decision.

### Research context

- Jeong, Kim and Kang's [KLOD](https://arxiv.org/abs/2608.27839) distinguishes target modification from preserving surrounding distributions during fine-tuning. ENDOGEN measures full-distribution KL on unrelated prose without updating weights or excluding tokens.
- Liu et al. [question the sensitivity of edit-locality scores](https://arxiv.org/abs/2601.17343). The lab reports route activation, exact retrieval, stopping, top changes, distribution drift and target loss separately.
- Fang et al. propose [AlphaEdit](https://arxiv.org/abs/2410.02355), projecting parameter changes into a protected null space. Suresh and Hariharan's [reproducibility study](https://arxiv.org/abs/2606.26783) reports limits across architectures and longer edit sequences. Neither setup supplies a guarantee for this residual intervention. No projection or parameter edit was deployed.

## First-write representations and information

For sparse slot rows $D_i$, define $s=\sum_i D_i/\|\sum_i D_i\|_2$ when the sum is nonzero. The direction is unchanged by permuting slots or multiplying the whole deposit by a positive scalar. A zero sum has no direction. Arbitrary rescaling of individual slots, cancellation and later writes need not preserve the statistic. In [v1.3](INFORMATION.md) the enrolled unseen reader on the isolated first write recovered **61/64** from the normalized sum and **9/64** from flattened slots. This is evidence of measurement sensitivity under a particular enrollment and metric. Neither the reader nor the result is a general invariance theorem.

For a uniform $M$-class label $Y$, fixed decoder of $S$ and its true error probability $e$, conditioning on the error indicator bounds $H(Y\mid S)$ by $h_2(e)+e\log_2(M-1)$. Hence

$$
I(Y;S)\ge \log_2 M-h_2(e)-e\log_2(M-1).
$$

Hold the enrolled references and replication fixed. Each replication uses 32 different balanced labels, one observation per identity. The disjoint unseen alphabets require conditioning on replication. The pooled error plug-ins 3/64 and 55/64 give **4.4948 and 0.1566 bits** at that fixed prior. The context sensitivity ranges are [3.9601, 5.0000] and [0.0182, 0.4214] bits. The [independent recount](../tools/information.py) groups twins in 16 contexts per replication. Resampling changes empirical frequencies. These numbers do not constitute population confidence bounds, recoverability on unknown classes or evidence of erasure when a decoder fails. Use actual label entropy for nonuniform priors.

## Associative state and revision

The v2.0 predecessor used width 2,048 and rank 64. The later shared ordinal key dimension is 62. In ENDOGEN let $N\le61$, $K=U^\top\in\mathbb R^{62\times N}$, $V\in\mathbb R^{2049\times N}$ and $W\in\mathbb R^{2049\times62}$. In code each association occupies a row of bank.U and bank.V, so the latter is $V^\top$. With $\lambda=0.25$,

$$
\min_W \|V-WK\|_F^2+\lambda\|W\|_F^2,\qquad W(KK^\top+\lambda I)=VK^\top.
$$

Uniqueness follows from the positive regularizer. Multiplying $(KK^\top+\lambda I)K=K(K^\top K+\lambda I)$ through by the corresponding solution operators yields the identity

$$
W=VK^\top(KK^\top+\lambda I)^{-1}=V(K^\top K+\lambda I)^{-1}K^\top.
$$

The [bank](../endogen/bank.py) factors $G=K^\top K+\lambda I$ in float64 and solves $Gw=K^\top q=b$. Its prediction is $Vw$. No explicit inverse is computed. Woodbury gives $q^\top P q=(q^\top q-b^\top w)/\lambda$ for $P=(KK^\top+\lambda I)^{-1}$. Admission requires positive $1-q^\top P q$, matching 64-bit lexical fingerprint, exact ordinal address and no quarantine. Coverage alone is insufficient.

With unit addresses, $G$ has eigenvalues in $[0.25,0.25+N]$, giving a condition number at most 245 in exact arithmetic. Floating-point normalization is approximate. Geometry diagnostics report actual spectrum, rank and pairwise collisions. Compactness bounds the number of active columns and arithmetic precision. It does not prove that ridge outputs are exact.

For the historical accumulated solution a column of weight $\beta$ gives $g=\beta Pu/(1+\beta u^\top Pu)$, $W'=W+(v-Wu)g^\top$, $P'=P-gu^\top P$. Removing an existing unit column from the normal equations subtracts $uu^\top$ and $vu^\top$ from the regularized Gram and cross-product, respectively. A permutation of equal-weight columns leaves both products unchanged, including conflicting values at one key. The v2.6 active set instead validates and atomically compacts the surviving columns plus the latest replacement. No recursive downdate of an inverse is performed. [Primal recomputation tests](../tests/test_bank_oracle.py) check both write orders, lengths, deletion, unrelated columns, rollback on rejection and full occupancy. Unchanged columns can still produce changed predictions through coupling.

## Encoding, native expression and stopping

Let $E_k,E_r$ be lexical embeddings and $R_0,\ldots,R_4$ the fixed projections seeded with $250100+201$. Ordinal $j$ uses

$$
u_j=\operatorname{unit}((E_kR_j)\odot\operatorname{sign}_+(E_rR_4)),\qquad
v_j=[\sqrt{2048}\,\operatorname{unit}(Dw_{y_j});\eta_j].
$$

Here $\operatorname{sign}_+(0)=1$, $D$ is the final RMS multiplier, $w_y$ is an observed vocabulary row, and $\eta_j$ is +1 at the last position and −1 elsewhere. The encoder normalizes in float64 then caps rounding overshoot in fp32. At query time the reader receives only current features and numerical state. The structural stop reads next-ordinal validity, discards its numerical value and stops at the four-token cap. Signed ridge predictions can disagree with observed ends even at enrolled addresses. In the [v3.2 archive](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/4709b4d36c80fa2f12230c9d72059d335ccb1afb/research/influence-v3-2/RESULTS.md) contrast had 328/328 ordered lengths and 282/328 exact sequences.

For raw read $r$ and pre-RMS current residual $h$, the [reader](../endogen/reader.py) uses $h'=h+t\|h\|\operatorname{unit}(r)$. The v0.1.0 comparator (v3.3 matched rule) computes the smaller of two bounded projection radii using the unconditioned and covariance-preconditioned directions. Both use the full head, no answer label. The [source code](../endogen/reader.py) retains the five fixed smooth-contrast steps and $10^{-5}\le t\le0.30$. Unrestricted logits are $W_U D h'/\sqrt{\operatorname{mean}(h'^2)+\epsilon}$. V1.9 target-aware oracle directions stay out of inference.

The v3.3 marked primary archive has 1,630/1,632 exact for raw and 750/1,632 (45.96%) for fitted tangent despite smaller reference error for tangent. That result motivates preserving raw. It supplies no guarantee for arbitrary prompts, new backbones, other memory loads or prose distortion.

## v0.2.0 read strength

Write $d=\operatorname{unit}(r)$ and $\tilde d=\operatorname{unit}(C^{-1}r)$, with $C$ the regularized head covariance and the inverse action evaluated by a Cholesky solve. Put $s=\sqrt{\operatorname{mean}(h^2)+\epsilon}$, $a=W_UDh/s$, $b_d=W_UDd\|h\|/s$ and $w=\operatorname{softmax}(\operatorname{head}(r))$. For either direction define

$$
x(t)=a+t b_d,\qquad
F_d(t)=\tfrac12\log\sum_i\exp\{2(x_i(t)-w^\top x(t))\}.
$$

Starting at zero, repeat five times

$$
t\gets\operatorname{clip}_{[10^{-5},0.30]}
\left(t+\frac{\max(F_d(t)-0.01,0)}{\max(-F'_d(t),0.01)}\right).
$$

Call the proposals $t_d,t_{\tilde d}$. The v0.1.0 reader always applies $t_s=\min(t_d,t_{\tilde d})$ **along $d$**. A solution for the second direction need not work along the first. The application now uses $t_d$ when $F_d(t_s)\ge\log(2)/2$ and retains $t_s$ otherwise. If two logits reach the weighted mean, their exponential terms alone sum to at least two. The converse can fail. This deterministic test indicates possible competition. It guarantees neither a correct answer nor low distortion. It uses no target, special token, restricted candidate list or token replacement.

The final RMS rescales every $x_i$ by one positive factor. Up to fp32 roundoff, the sign of the $i,j$ margin is therefore the sign of $a_i-a_j+t(b_{d,i}-b_{d,j})$. On the two archived failures the base exclamation-minus-space gap was −5.89746. The slopes were 63.55198 and 63.21444, so winning **against space** required gains above approximately 0.09280 and 0.09329. At equality the logits tie. The old gains were 0.08469 and 0.08477. The new gains were 0.12126 and 0.12190. [Measured native logits](EVIDENCE.md) verify the sign change against space and the full-head winner. Those comparisons are offline diagnostics. Neither rival nor desired token enters the policy.

## Preservation identities

For base logits $z$, changed logits $z'=z+\delta$, $p=\operatorname{softmax}(z)$ and $q=\operatorname{softmax}(z')$, write $F(t)=\log\sum_j\exp(z_j+t\delta_j)$. Then $F'(0)=E_p[\delta]$ and $F''(t)=\operatorname{Var}_{\operatorname{softmax}(z+t\delta)}(\delta)$. Subtracting the two log probabilities at observed target $y$ gives

$$
\Delta\mathrm{NLL}_y=F(1)-F(0)-\delta_y
=\mathrm{KL}(p\|q)+E_p[\delta]-\delta_y.
$$

Taylor's theorem with integral remainder gives

$$
\mathrm{KL}(p\|q)=F(1)-F(0)-F'(0)
=\int_0^1(1-t)\operatorname{Var}_{\operatorname{softmax}(z+t\delta)}(\delta)\,dt .
$$

All logarithms here are natural. A single observed loss can decrease while KL is positive. Common logit offsets change neither distribution nor loss. [Tests](../tests/test_distortion.py) recompute both identities using float64 log-softmax and 64-node Gauss–Legendre quadrature with tolerance $10^{-12}$ on small fixtures. The v0.3 smoke used 32 nodes and reported quadrature error separately. The v0.4 and v0.5 independent replays use the prospective 64/128-node policy.

The original fixed-donor gate requires the upper paired 95% excess-loss endpoint at most **0.25 nats in every stratum**. The [historical cache](../evidence/iwt-reference.json) retains its failure. An explicit relevance boundary can avoid unintended reads on prose. It cannot establish that an actual unrelated displacement is harmless. No route success or small smoke overrides the independent gate.
