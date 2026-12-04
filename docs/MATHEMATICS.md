# ENDOGEN v0.2.0 · Mathematical continuity

The equations below describe the pinned implementation. [Lineage](LINEAGE.md) links each research stage to the original sources. [Provenance](PROVENANCE.md) maps code files to those sources. Results from IWT and this local smoke have different scopes.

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

All logarithms here are natural. A single observed loss can decrease while KL is positive. Common logit offsets change neither distribution nor loss. [Tests](../tests/test_distortion.py) recompute both identities using float64 log-softmax and 64-node Gauss–Legendre quadrature with tolerance $10^{-12}$ on small fixtures. Smoke receipts use 32 nodes for forced logits and report quadrature error separately.

The original fixed-donor gate requires the upper paired 95% excess-loss endpoint at most **0.25 nats in every stratum**. The [historical cache](../evidence/iwt-reference.json) retains its failure. An explicit relevance boundary can avoid unintended reads on prose. It cannot establish that an actual unrelated displacement is harmless. No route success or small smoke overrides the independent gate.
