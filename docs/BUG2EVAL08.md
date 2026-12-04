# Offline conversation boundary checks

Four deterministic, deliberately injected mutations exercise the [v0.8 scope translator](../endogen/scope08.py). They represent possible software regressions. None was observed in v0.7. Each case starts at the translator's validated, stripped single-line input boundary.

| Case | Injected behavior | Required behavior |
| --- | --- | --- |
| [Opt-in](../evidence/bug2eval08/scope_opt_in/metadata.json) | Ignore the disabled scope | Pass natural requests through unchanged when disabled. Respect explicit chat when enabled. |
| [Correction](../evidence/bug2eval08/scope_correction/metadata.json) | Translate an update as a new teaching | Route personal and project updates to replacement. Keep creation and forgetting distinct. |
| [Ambiguity](../evidence/bug2eval08/scope_ambiguity/metadata.json) | Accept unclear project names | Clarify ambiguous references and reserved names. Accept a named project. |
| [Non-use](../evidence/bug2eval08/scope_nonuse/metadata.json) | Divert ordinary conversation to a memory query | Send “What color is the sky?” to chat. Query memory only for the corresponding explicit project request. |

The [adapter](../tools/bug2eval08.py) pins the entire translator by SHA-256 and reconstructs each single-site mutation. Both sides share an identical protected verifier and empty package initializer. Each mutated snapshot failed its intended assertion with exit 1. All four reference snapshots exited 0. The [receipt](../evidence/bug2eval08/receipt.json) records the hashes and verdicts. The checks cover command translation only. Authorization at execution, bank transactions, native recall and the 0.25-nat forced-exposure gate each require separate evidence.

## Replay

Run from the ENDOGEN checkout. The first command checks the archived fixtures and tamper detection without Bug2Eval. The second executes both snapshots from each pair using a trusted, clean local [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) under its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE). No model, state file or network access is needed.

```sh
python -B -m unittest discover -s tests -p test_bug2eval08.py -v
python -B tools/bug2eval08.py ../bug2eval
```

For a separate fixture copy, append `--capture ../fresh-scope-cases` to the second command. The destination must be new. Keep the original evidence unchanged.
