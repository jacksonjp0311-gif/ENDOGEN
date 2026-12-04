# Contextual use and restraint · v0.9

## Research translation

[Chang and Chen, LOCOMO-CONV](https://arxiv.org/html/2609.03467v2) found that conversational framing can make evidence harder to retrieve, and that retrieval success and response quality can diverge. ENDOGEN pairs a direct question with a request that puts the same binding to use. A third request keeps the subject but changes the intent to ordinary conversation. This isolates one failure mode of a keyword rule. Measure the route and the resulting native value separately. Returning the right value in a supported template says little about open-ended dialogue quality.

[Wu et al., LongMemEval](https://arxiv.org/html/2410.10813v2) separate writing useful information, retrieving it and reading it back. Their update and abstention tasks motivate checking that an authorized correction supersedes the old value, an unrelated field survives, and a missing or deleted binding produces no guess. Reopening a stream in another process tests persistence. It cannot establish reasoning over long histories or dates.

The two synthetic histories were written independently for ENDOGEN. They contain no benchmark conversations, gold answers or official evaluation code from either paper. All results are local engineering checks. Multiple turns, controls and token positions from one history remain paired observations.

## Which decisions count

For each scored request, set $S=1$ when a specific existing assertion should be used, either directly or in context. The intended label comes from the scenario before scoring. Let $A=1$ if the runtime actually applies a nonzero memory displacement during the response. Looking up a key or merely mentioning the subject is insufficient. Count a wrong value after a relevant activation as an expression or binding failure even if routing was correct.

| Intent | Expected behavior |
|---|---|
| Direct recall | Retrieve and attribute the saved assertion |
| Relevant use | Apply the requested preference or project field with clear attribution |
| Same subject, general intent | Bypass memory and compare with untouched Qwen |
| Unresolved reference | Clarify before any read or generation |

A specific request for a missing binding calls for abstention. It belongs with clarification and ordinary bypass in $S=0$ for activation scoring. Exclude management operations such as writes, resets and scope changes.

Relevance precision is $TP/(TP+FP)$ and recall is $TP/(TP+FN)$, with $TP$ counting $A=S=1$. Clarification coverage is the fraction of designated ambiguous turns that receive a clarification before lookup. Count native exact recall over all intended positive turns, including missed activations. Report an empty denominator as undefined.

## What an activation error costs

On a population with a defined target and a matched ordinary baseline, let $D=\log(p_y/q_y)$ be signed excess loss in nats. Write $E=\{A=1,S=0\}$. For integrable $D$ and $P(E)>0$,

$$
\mathbb E[\mathbf 1_E D] = P(E)\,\mathbb E[D\mid E].
$$

This follows by restricting the expectation to $E$ and normalizing its probability mass. Identical bypass logits imply $D=0$ on inactive turns. If bypass itself changes the prompt or distribution, add the separate contribution from $A=0,S=0$ to describe total irrelevant-turn drift.

With zero observed errors the empirical event contribution is zero and its conditional mean is undefined. This gives no upper bound on the severity of a future error. Keep the denominator fixed within each estimate. Chat without a designated target supports forward KL and token parity. Clarifications and abstentions without logits have no distribution score. Never multiply an activation frequency across all routes by a displacement cost from a different sample. A simulated wrong activation measures sensitivity on chosen recipients only.

For matched logits, set $\delta=z'-z$, $R=\max\delta-\min\delta$ and $C=\log\mathbb E_p[\exp(\delta)]$. The [existing derivation](BOUNDS07.md) gives

$$
D=C-\delta_y\le R,\qquad
\mathrm{KL}(p\Vert q)=C-\mathbb E_p[\delta]\le R^2/8.
$$

These sufficient bounds concern the actual logit change at a fixed prefix. Evaluate the observed quantities separately. The [historical fixed-donor test](../evidence/v0.3.0/trace.jsonl) retains the paired upper 95% endpoint requirement of at most 0.25 nats in each required stratum. Successful bypass cannot pass that test. The [v0.8 evidence](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/v0.8.0/docs/EVIDENCE.md) already illustrates why these measurements must stay separate.
