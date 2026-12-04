# v0.9 · Historical conversation routing failures

The [v0.8.0 translator](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/eebf45229a1bc2a6fb429007d1b1d90556cd330a/endogen/scope08.py) reproduced three defects on independently authored benign text. The [v0.9 translator](../endogen/context09.py) passed the same checks. Each input is one validated, stripped line with opt-in scope enabled.

| Input | v0.8 observed route | v0.9 required and observed route |
|---|---|---|
| [Update my favorite snack to cake if available.](../evidence/bug2eval09/conditional_update/metadata.json) | `/replace favorite snack cake if available` | Clarify before sending a replacement |
| [Remember that my favorite snack is maybe cake.](../evidence/bug2eval09/uncertain_teach/metadata.json) | `/teach favorite snack maybe cake` | Clarify before sending a new assertion |
| [What is a project plan?](../evidence/bug2eval09/general_project/metadata.json) | Clarify | `/chat What is a project plan?` |

The first two cases demonstrate that the historical translator sent uncertain requests down a write path. The fixtures stop at command translation. They make no claim about a completed bank transaction, native output, or scientific preservation.

## Evidence and replay

The [adapter](../tools/bug2eval09.py) extracts the full reference module from the pinned Git tree during capture. The second snapshot adds the full contextual router and leaves the reference intact. Both workspaces share a protected verifier, empty initializer and identical reference. The verifier imports the contextual router when present. It checks neighboring valid commands, opt-out, ambiguity and chat before testing the exact historical response. Each historical run exited 1 at its named assertion and each repaired run exited 0. The [receipt](../evidence/bug2eval09/receipt.json) records source, verifier and archive hashes.

From the repository root, inspect the fixtures offline and replay using a trusted clean [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) under its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE).

```sh
python -B -m unittest discover -s tests -p test_bug2eval09.py -v
python -B tools/bug2eval09.py ../bug2eval
```

The first command inspects hashes and tests tamper rejection without executing archive contents. The second executes the protected checks. To reconstruct a separate copy from full Git history, append `--capture ../fresh-context-cases` to the second command with an unused destination. No model, state file or network access is needed.
