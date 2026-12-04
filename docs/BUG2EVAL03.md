# Offline preservation controls · v0.3.0

These two **injected faults** exercise the [preservation diagnostic](../endogen/preservation.py). Each pair contains the unmodified v0.3.0 module and a disposable copy with one expression changed. Neither defect was observed in the released reader. The controls use deterministic, synthetic numbers. They require no Qwen checkpoint, user data, torch, training or repair agent.

| Pair | Deliberate fault | Expected behavior |
|---|---|---|
| [Target term](../evidence/bug2eval03/target_term/metadata.json) | Reverse the signed correction in the target-loss identity. | Recover a positive correction of ln 2 and a zero residual within roundoff. |
| [Zero donor](../evidence/bug2eval03/zero_donor/metadata.json) | Permit a zero-norm displacement when source and recipient hashes agree. | Accept a unit displacement, then reject a zero displacement even when both records agree. |

For the first fixture the logits change from three zeros to ln 2, ln 8 and ln 4. The first token's probability falls from 1/3 to 1/7. Mean logit change under the base distribution is ln 4, and target change is ln 2. Thus KL is ln(7/6), the target correction is ln 2 and the excess loss is ln(7/3). Reversing the correction should trigger the named assertion. The second fixture hashes little-endian pairs of synthetic floats. Matching hashes and norms alone cannot establish the semantics of a donor or reconstruct a missing vector.

## Offline replay

Use a trusted local [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) at commit `8b794dec92a41a3c974f378517b229cbe6c816d1`, under its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE). Run from ENDOGEN.

```sh
python -B -m unittest discover -s tests -p "test_bug2eval*.py"
python -B tools/bug2eval03.py ../bug2eval
```

The first command checks archive contents, protected paths and recorded verdicts using the standard library. The second invokes Bug2Eval on both sides of each new pair in temporary workspaces. The [v0.3 adapter](../tools/bug2eval03.py) registers the controls only during the check and reuses the [previous capture and validation API](BUG2EVAL.md). Its five prior cases remain separate and unchanged. To capture new copies, append `--capture ../new-preservation-pairs` to the second command and choose a nonexistent destination. Compare module and verifier hashes across environments, since creation times and compression bytes can differ.

The [receipt](../evidence/bug2eval03/receipt.json) records the two expected named assertion failures with exit 1, both reference passes with exit 0 and the protected verifier and archive hashes. Both sides always run `python -B verify.py` with a 60-second timeout. The verifier and empty package marker must be identical within each pair. Unexpected exceptions, modified verifiers and timeouts fail validation. Execute only trusted fixtures. The checks give no evidence about native recall or performance under the 0.25-nat forced-prose criterion.
