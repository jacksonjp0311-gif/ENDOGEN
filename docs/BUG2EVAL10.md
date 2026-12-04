# v0.10 · Uncertain changes and ambiguous deletion

Three independently written requests exposed real defects in the [v0.9.0 router](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/6b5b276b3ce0f69178b6957e540f62fc0633d3aa/endogen/context09.py). Each case starts with one validated line and conversational scope on. The [v0.10 intent check](../endogen/intent10.py) asks for clarification in each case.

| Input | v0.9 command | Why clarification is needed |
|---|---|---|
| [Update my favorite snack to cake I think.](../evidence/bug2eval10/hedged_edit/metadata.json) | `/replace favorite snack cake I think` | The trailing hedge became part of a replacement value. |
| [Remember that my favorite snack is apparently cake.](../evidence/bug2eval10/tentative_teach/metadata.json) | `/teach favorite snack apparently cake` | Uncertain wording was accepted as a definite assertion. |
| [Forget the venue of project someone.](../evidence/bug2eval10/ambiguous_delete/metadata.json) | `/forget someone venue` | The indefinite reference was interpreted as a project name. |

These tests end at command translation. They establish which operation would be requested. They do not establish a completed write, deletion or native model response. For a literal project named `someone`, the explicit slash command remains available.

## Reproducible checks

The [adapter](../tools/bug2eval10.py) obtains the original `context09.py` and `scope08.py` from commit `6b5b276` during capture. Each before/after pair shares an empty package initializer, both original modules and one protected verifier. Only the repaired snapshot includes `intent10.py`. The verifier checks opt-out and legitimate adjacent teach, edit, delete, lookup, clarification and chat behavior before testing the target line. All three historical snapshots reached the named assertion and exited 1. All three repaired snapshots exited 0. The [receipt](../evidence/bug2eval10/receipt.json) records the source, verifier and archive hashes, including the full repaired module digest.

From the repository root, use a trusted, clean [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) under the [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE).

```sh
python -B -m unittest discover -s tests -p test_bug2eval10.py -v
python -B tools/bug2eval10.py ../bug2eval
```

The first command checks provenance, hashes and tamper rejection offline without executing archive contents. The second runs the protected verifiers. To regenerate a separate copy with full Git history, append `--capture ../fresh-authorization-cases` to the second command and use a new destination. No model or user state is required.
