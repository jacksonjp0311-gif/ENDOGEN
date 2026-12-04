# What ENDOGEN inherits from IWT

The measurements here are historical. Each row has its own tasks and controls. Cross-version differences cannot establish improvement on a common test.

| IWT evidence | Finding and engineering consequence |
|---|---|
| [v1.9 · 2aa725d](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/2aa725d17b6d4b814601f56ffbc7ddaeb7235acd/research/causal-v1-9/RESULTS.md) | Intact Qwen answered 24/24 single and 48/48 crossed development questions. Privileged intact-state transfers worked. The old packets missed all four head-geometry cases. The [target-aware oracle](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/2aa725d17b6d4b814601f56ffbc7ddaeb7235acd/research/causal-v1-9/MATH.md) operated after normalization and stays outside inference. |
| [v2.0 · a1d8127](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/a1d81273d68ecc4a0ad5ed2ce1139f2095c18879/research/associative-v2/RESULTS.md) | A 2,048 × 64 fp32 association matrix produced a measurable native gain after reset, with poor unrestricted accuracy and interference. ENDOGEN adapts its [cache-free decoder and reset trace](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/a1d81273d68ecc4a0ad5ed2ce1139f2095c18879/research/associative-v2/runtime20.py). |
| [v2.4 · 367f484](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/367f48424718028d62f162827c1d08851e95b126/research/alignment-v2-4/RESULTS.md) | [Frozen output-row encoding](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/367f48424718028d62f162827c1d08851e95b126/research/alignment-v2-4/geometry24.py) with B_gate achieved 4,032/4,032 fixed-position one-token answers. Moving fields and two-token recall failed. |
| [v2.5 · 3824772](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/38247729ae37322312b99140ac77177cbe1a5490/research/ordered-v2-5/RESULTS.md) | [Shared ordinal addresses](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/38247729ae37322312b99140ac77177cbe1a5490/research/ordered-v2-5/address25.py) supported 9,216/9,216 primary sequences. The accumulated ridge system answered only 11/32 replacements correctly. |
| [v2.6 · 93bd60b](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/93bd60be36abbbc465da17b1110b229fbce081b6/research/mutable-v2-6/RESULTS.md) | [Active-set replacement](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/93bd60be36abbbc465da17b1110b229fbce081b6/research/mutable-v2-6/bank26.py) removed superseded associations. Revision passed in the marked grammar. Forced unrelated reads failed all four strata. ENDOGEN also retains the subsequent [membership and quarantine checks](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/qualification-v3-0/interface30.py). |
| [v3.2 · 4709b4d](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/4709b4d36c80fa2f12230c9d72059d335ccb1afb/research/influence-v3-2/RESULTS.md) | [Structural stopping](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/4709b4d36c80fa2f12230c9d72059d335ccb1afb/research/influence-v3-2/termination32.py) reached the intended length on 328/328 ordered tests. Contrast recovered 1,477/1,632 primary sequences and failed forced preservation. |
| [v3.3 · 76a3f7a](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/RESULTS.md) | The [matched raw control](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/alignment33.py) recovered 1,630/1,632 primary and 317/328 ordered sequences. The selected tangent reader recovered 750/1,632 primary sequences. ENDOGEN uses the raw direction. Every reader failed forced preservation. |

## Equations implemented in this prototype

**Write.** The [explicit interface](../endogen/relevance.py) resolves single-token key and relation embeddings $k,l$ from the current input. For ordinal $p=0,\ldots,3$, [address.py](../endogen/address.py) computes

$$
u_p=\operatorname{unit}\left((A_p^\top k)\odot\operatorname{sgn}_+(A_4^\top l)\right),
\qquad v_p=\begin{bmatrix}s\,\operatorname{unit}(D w_{y_p})\\ e_p\end{bmatrix}.
$$

Seed 201 fixes the shared projections. Each $A_i$ is $2048\times62$. A zero relation coordinate uses the positive sign. $D$ is the diagonal final RMS multiplier, $w_{y_p}$ the vocabulary row of the **observed** value, $s=\sqrt{2048}$ the [storage scale](../endogen/engine.py), and $e_p$ is +1 at the end and −1 elsewhere. The row direction includes an fp32 norm cap. These vectors have a vocabulary interpretation and should be treated as sensitive even without stored text.

**Read.** Use mathematical columns $U\in\mathbb R^{62\times N}$ and $V\in\mathbb R^{2049\times N}$ for the active, unsuppressed ordinals. [bank.py](../endogen/bank.py) stores their transposes. Up to 61 **tokens** fit. A complete replacement removes stale trailing ordinals. For a verified query address $q$,

$$
G=U^\top U+0.25I,\quad b=U^\top q,\quad G a=b,\quad
[r;\eta]=Va,\quad c=1-\frac{q^\top q-b^\top a}{0.25}.
$$

The transient fp64 Cholesky solve uses a positive definite matrix even for dependent columns. For exact unit columns, $\kappa_2(G)\le1+4N\le245$ by the trace bound. See the [rounding allowance](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/93bd60be36abbbc465da17b1110b229fbce081b6/research/mutable-v2-6/MATH.md). Positive coverage confidence $c$ alone cannot establish membership. [state.py](../endogen/state.py) also requires a unique fingerprint and ordinal match, exact address agreement and no quarantine. Ridge coupling can change predictions for a binding even if its stored columns remain identical.

**Express and stop.** For pre-normalization residual $h$, [reader.py](../endogen/reader.py) applies the matched raw intervention on a valid read,

$$
h'=h+t\|h\|_2\operatorname{unit}(r),\qquad
L=\frac{W D h'}{\sqrt{\operatorname{mean}((h')^2)+\epsilon}}.
$$

The smaller of two [contrast radii](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/4709b4d36c80fa2f12230c9d72059d335ccb1afb/research/influence-v3-2/influence32.py) sets $t$ in $[10^{-5},0.30]$. One uses the raw axis and the other uses a regularized head-covariance solve. Only the raw axis enters the displacement. The unrestricted frozen head selects the next token. Continuation requires a valid next ordinal and stops at four tokens. The signed ridge output $\eta$ supplies a diagnostic. A correct length can coexist with a wrong answer.

The [v3.3 panels](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/DATA.md) repeat 24 independent primary contexts. Across their four panel–seed strata the raw control's mean forced excess loss was 1.563–4.210 nats. A norm cap offers no pointwise probability guarantee. Automatic fallback parity cannot satisfy the original 0.25-nat forced-exposure upper-confidence-limit test.
