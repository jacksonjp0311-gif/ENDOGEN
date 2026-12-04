# Recovery and single-turn chat regressions

The three v0.6 cases are **controlled mutations**. The v0.5 timeout was real. Its [saved partial report](../evidence/v0.5.0/partial.json) records four scored recall IDs in stream 0, no completed chat, and a release HOLD. The adapter checks the historical report's SHA-256 and decision before using only the four IDs for the ledger fixtures. No past inference is repeated. The reference functions check accounting and message framing. They cannot authorize a restart or establish a memory benefit.

| Protected pair | Injected fault | Reference requirement |
|---|---|---|
| [partial_panel](../evidence/bug2eval06/partial_panel/metadata.json) | Accept an incomplete prefix, even without a normal close | The exact non-empty ordered panel must appear once and close successfully. Missing, repeated and reordered results fail. |
| [repeat_score](../evidence/bug2eval06/repeat_score/metadata.json) | Reject a proposal only if every case has already been scored | Any overlap with scored IDs fails, even when mixed with new IDs. A disjoint proposal passing this accounting check grants no permission to run. |
| [chat_turn](../evidence/bug2eval06/chat_turn/metadata.json) | Drop the user turn terminator | Ordinary content must be framed as one complete user turn with the fixed assistant prefix. The verifier checks consecutive messages, the length bound and invalid IDs. |

The first two cases package the entire [ledger source](../tools/ledger06.py) under the fixture package name. The third extracts only the [frame function](../endogen/chat.py). It uses synthetic token IDs and performs no tokenization or generation. Neither the inserted faults nor the tiny verifiers execute inside the application. Chat quality, native parity, driver reliability, and forced-language preservation require separate evidence.

## Offline reproduction

Use a trusted local checkout of [Bug2Eval 0.1.3](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) at the pinned commit under its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE). The four integrity and ledger tests use only Python. The second command runs both sides of each pair through Bug2Eval in disposable directories.

```sh
python -B -m unittest discover -s tests -p test_bug2eval06.py -v
python -B tools/bug2eval06.py ../bug2eval
```

[Capture and replay](../tools/bug2eval06.py) reuse the protected verifier and source checks from the [original adapter](../tools/bug2eval_cases.py). Each `python -B verify.py` run has a 60-second limit. All three injected variants exited 1 at their named assertions, and each corresponding reference exited 0. The protected files were intact and no verifier timed out. The [receipt](../evidence/bug2eval06/receipt.json) records the verifier, module and archive hashes alongside both exit codes.

For a fresh offline fixture capture only, append `--capture ../new-v06-fixtures` to the second command and supply a nonexistent directory. Capture dates may differ. Keep archived evidence immutable. Human review remains necessary for engineering changes.
