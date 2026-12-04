# Distribution-preservation audit · v0.7

[Offline verifier](../tools/bounds07.py) · [Numerical fixtures](../tests/test_bounds07.py) · [v0.6 receipts](../evidence/v0.6.0/trace.jsonl)

## What the range guarantees

Use finite logits over the same nonempty vocabulary. Let $p=\operatorname{softmax}(z)$, $q=\operatorname{softmax}(z+\delta)$, $a=\min_i\delta_i$, $b=\max_i\delta_i$ and $R=b-a$. All losses use natural logarithms. A common logit shift affects neither distribution nor the range.

Define $F(t)=\log\sum_i \exp(z_i+t\delta_i)$ and $p_t=\operatorname{softmax}(z+t\delta)$. Direct differentiation gives $F'(t)=E_{p_t}\delta$ and $F''(t)=\operatorname{Var}_{p_t}(\delta)$. Write $C=F(1)-F(0)=\log E_p[e^\delta]$. For any token $y$,

$$
\Delta\mathrm{NLL}_y = \log(p_y/q_y) = C-\delta_y
= \mathrm{KL}(p\Vert q)+E_p\delta-\delta_y.
$$

This signed change may be negative. Since $a\le C\le b$, every token satisfies $-R\le\Delta\mathrm{NLL}_y\le R$. The exact worst-case increase is $C-a$. Averaging under $p$ cancels the target-specific term. Integrating the second derivative twice gives

$$
\mathrm{KL}(p\Vert q)
= F(1)-F(0)-F'(0)
= \int_0^1 (1-t)\operatorname{Var}_{p_t}(\delta)\,dt
\le R^2/8.
$$

For the last inequality, variance is the minimum expected squared deviation over constant centers. Choosing the midpoint $(a+b)/2$ bounds each squared deviation by $R^2/4$. The weight integrates to $1/2$. This coefficient is sharp in the small-change limit for two equal base logits and perturbations $(-t,t)$, where KL is $\log\cosh(t)$.

A range at most 0.25 guarantees every token's excess is at most 0.25 nats. A range at most $\sqrt{2}$ suffices for KL at most 0.25 nats, a different criterion. Neither range test is necessary. In the fixture $z=(0,-30)$ and $z'=(0,-20)$, the range is 10 yet even the worst increase and the KL are below 0.25. A failed certificate cannot identify a failed measurement. Similarly, a small target loss need not imply small KL. These diagnostics impose no routing rule and never select a token, strength or reader.

## Offline calculation

```sh
python -B -m unittest discover -s tests -p test_bounds07.py
python -B tools/bounds07.py
python -B tools/bounds07.py --json
```

The verifier works in float64. It checks the signed identity over **every** vocabulary entry, including on chat steps without a designated target. It reports target-specific fields as null on those steps. A blocked log-add-exp calculation supplies direct log probabilities. A separate centered exponential-sum calculation checks the log-partition and expectation. A symmetric Jacobi eigensolve generates Gauss–Legendre rules independently of the [earlier implementation](../tools/precision04.py). Both 64- and 128-node centered-variance integrals must agree with direct KL and one another to absolute tolerance 1e−7. Scalar and bound violations use the inherited 1e−10 tolerance. A numerical pass validates arithmetic only. Extremely concentrated logit paths can exceed quadrature accuracy, and such a discrepancy fails verification.

## Historical check

The pinned [v0.6 manifest](../evidence/v0.6.0/sha256.json) authenticates the trace and summary, and the verifier checks each decompressed vector digest. Twelve pairs across two previously scored streams comprise two automatic prose controls, six genuine donor transplants and four unlabeled chat steps. This archive adds zero fresh contexts.

| v0.6 arm | Stream | R | KL upper bound | Measured KL | Target excess |
|---|---:|---:|---:|---:|---:|
| Automatic prose | both | 0 | 0 | 0 | 0 |
| Chat, both steps | both | 0 | 0 | 0 | — |
| First | 0 | 17.4423 | 38.0293 | 5.9197 | 6.0000 |
| First | 1 | 21.1731 | 56.0376 | 10.4635 | 10.2123 |
| Second | 0 | 7.0123 | 6.1465 | 0.0431 | 0.0678 |
| Second | 1 | 8.6060 | 9.2579 | 0.4503 | 0.3362 |
| Revised second | 0 | 15.2209 | 28.9597 | 0.8920 | 1.0387 |
| Revised second | 1 | 16.2209 | 32.8897 | 4.1132 | 4.7111 |

No upper bound was violated. Maximum absolute errors were under 3.56 × 10⁻¹⁵ for the all-token signed identity, 7.28 × 10⁻¹⁵ for independent partition KL, and 8.89 × 10⁻¹⁵ for either quadrature and archived scalar agreement. The second donor in stream 0 illustrates why observed behavior matters even when the sufficient certificate is loose. The [registered v0.6 gate](PROTOCOL06.md) remains failed for every forced stratum. The inactive ordinary path cannot establish preservation under forced influence.
