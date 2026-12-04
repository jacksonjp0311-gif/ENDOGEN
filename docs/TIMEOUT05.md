# Chat parity after a deadline · post-run control

The [recorded v0.5 run](../evidence/v0.5.0/trace.jsonl) returned an explicit time-budget error on the group-0 ordinary chat request. Native expression and stopping were skipped. There were zero observed continuation steps and zero comparison steps. This leaves chat parity **unmeasured**. It does not establish zero distortion, a mismatch between completed continuations or a working timeout repair.

We added one **deliberately injected scoring fault** after the run. It lives only in a disposable copy of the [auxiliary classifier](../tools/timeout05.py). Neither the frozen model worker nor the registered scorer was changed. The underlying resource failure is real. The incorrect treatment of missing evidence is a hypothetical regression. The classifier is independent of the release decision.

The verifier uses a reduced copy of the recorded status, reason and empty arrays, with no prompt or bank image. Before checking the case the adapter confirms the original group, skipped stages and lack of emitted tokens against the archive. Synthetic controls also cover a nominal completion with no outputs, a one-step response, a complete matching two-step response and a measured discrepancy.

- The faulty side accepts equal token lists as a match even when a completion or required observations are missing. It fails the named assertion.
- The unchanged reference requires a successful completion, exactly two emitted tokens and two untouched tokens, two finite logit comparisons in [0, 0.001], the same winners and an inactive memory path. The observed error is classified as incomplete.

## Replay

Use the same trusted, clean [MIT-licensed Bug2Eval checkout](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE) and [setup](BUG2EVAL05.md) as the five pre-run v0.5 pairs. This sixth pair is a separate post-run diagnostic.

```sh
python -B -m unittest discover -s tests -p test_timeout05.py
python -B tools/timeout05.py ../bug2eval
```

The first command checks the boundary and the archived verifier contract without running a snapshot. The second runs both trusted snapshots locally via Bug2Eval. To recapture, append `--capture ../fresh-chat-parity` with a new destination. The [receipt](../evidence/timeout05/receipt.json) records the source and verifier hashes, the named assertion failure with exit code 1, the reference pass with exit code 0 and unchanged verifier bytes. Its timeout flag refers only to those tiny offline executions. No Qwen load, new inference, training or automatic repair occurs. Keep the resource failure for human review.
