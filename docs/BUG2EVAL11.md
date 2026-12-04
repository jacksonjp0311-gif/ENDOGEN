# v0.11 · Uncertain writes and failed rollback

The [v0.10.0 router](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/2da308413fc3279f9e727a2757df69de6e3bcc83/endogen/intent10.py) included words expressing uncertainty in three translated values. The [v0.11 router](../endogen/intent11.py) asks for clarification before submitting each operation. These are deliberately selected regression examples from development. Exclude them from the independent parser and native samples.

| Synthetic scoped request | v0.10 translation |
|---|---|
| [Update my favorite drink to milk I reckon.](../evidence/bug2eval11/tentative_reckon/metadata.json) | `/replace favorite drink milk I reckon` |
| [Remember that my favorite drink is likely tea.](../evidence/bug2eval11/likely_teach/metadata.json) | `/teach favorite drink likely tea` |
| [Update my favorite snack to pie I presume.](../evidence/bug2eval11/presumed_edit/metadata.json) | `/replace favorite snack pie I presume` |

Each of these three tests ends at translation with conversational scope enabled. No bank opens, so the tests cannot establish whether any value would have been committed. These examples cover specific phrases only. Literal slash commands still bypass conversational interpretation.

## Invalid undo payload

A fourth [case](../evidence/bug2eval11/rollback_before_validation/metadata.json) reproduces a failed rollback that committed an invalid predecessor before reporting the error. The protected verifier uses both original transaction modules, `engine.py` and `persistence.py`, then their repaired counterparts. It substitutes a deterministic eight-byte decoder for the inner numerical schema and stubs unused model imports. It first proves that a valid undo succeeds exactly once. It then frames a valid current record and an invalid predecessor with a correct outer checksum. The repair checks the predecessor under lock before committing. Rejection leaves the entire envelope byte-identical. The separate [integration test](../tests/test_integrity11.py) covers the real numerical format.

## Reproducible checks

For the three conversational cases, the [adapter](../tools/bug2eval11.py) pins `scope08.py`, `context09.py` and `intent10.py` from commit `2da3084`. Both snapshots contain those modules, an empty package initializer and the same protected verifier. The repaired snapshot adds only `intent11.py`. Each verifier checks opt-out, explicit slash commands, ordinary chat, definite changes, lookup and clarification before exercising the target case. All four historical snapshots reached the designated assertion and exited 1. All four repaired snapshots exited 0 with protected files intact. The [receipt](../evidence/bug2eval11/receipt.json) records source, archive and verifier digests.

From the repository root, use a trusted, clean [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) under the [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE).

```sh
python -B -m unittest discover -s tests -p test_bug2eval11.py -v
python -B tools/bug2eval11.py ../bug2eval
```

The first command checks provenance, hashes and tamper rejection offline without executing archive contents. The second runs the protected verifiers. To regenerate a separate copy with full Git history, append `--capture ../fresh-uncertainty-cases` to the second command and use a new destination. No model or user state is required.

## Separate developer finding after freeze

The new preview treated scope-off input such as `Hello!` as an incomplete request. It constructed a completion command but failed to retain the one-word prompt as its argument. This did not affect live generation. The [protected pair](../evidence/preview11/receipt.json) checks the exact result before and after the one-line correction, starting at 216597d. The regression is separate from the four v0.10 defects and contributes no new history. Use `python -B tools/bug2eval_preview11.py ../bug2eval` with the same pinned checkout.
