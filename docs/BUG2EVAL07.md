# Historical question parser regressions · v0.7

The [v0.6.0 console](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/3a40e61c663a7c4a624aa5cd594e4969bda869d5/endogen/cli.py) exhibited all three behaviors in a clean checkout. The cases target an existing question template. The direct check called `_canonical` without a session, memory or model. The protected verifier maps an `AmbiguousQuestion` exception to the ambiguous category, other `ValueError` exceptions to unsupported, and successful translation to the returned command. This matches the old console's treatment of the tested exceptions.

| Case | Request | Observed at v0.6.0 | Repaired behavior |
|---|---|---|---|
| [Comma-separated keys](../evidence/bug2eval07/comma_choices/metadata.json) | `/ask What color is bird, lake?` | Unsupported syntax | Ask the user to select a single binding |
| [Repeated punctuation](../evidence/bug2eval07/double_question/metadata.json) | `/ask What color is bird??` | Mistakenly reported multiple questions | Unsupported syntax, request one final question mark |
| [Ordinary spaces](../evidence/bug2eval07/ask_spaces/metadata.json) | `/ask   What  color is bird?` | Rejected an existing form with repeated spaces | Translate to `/query bird color` |

The first two repairs change classification. Both versions reject those requests before querying memory. The third addresses the inconsistent handling of printable spaces within an existing question template. Every verifier also tests a valid question, a genuine ambiguity, a hidden tab and plain unmarked prose. This is a bounded parser check. It gives no score for retrieval, native expression, general language understanding or distribution preservation.

## Evidence boundaries

The [adapter](../tools/bug2eval07.py) authenticates the historical console through Git and a SHA-256 pin at capture. It extracts the exact parser definition, relevant imports and question usage assignment from each console. Both reduced packages include the unchanged question, dialogue and line-validation modules. The repaired package also includes the [new request parser](../endogen/requests07.py) in full. This omits application startup and model imports. Each pair has a byte-identical protected verifier and empty package initializer.

The [receipt](../evidence/bug2eval07/receipt.json) records the original full console digest, candidate source digests, dependency hashes, verifier hashes, archive hashes and outcomes. These are historical reduced reproductions of directly observed behavior, with no injected fault. All three original snapshots exited 1 at the expected named assertion. All repaired snapshots exited 0. No verifier changed or timed out. The pinned MIT Bug2Eval release is 0.1.3 at `8b794dec92a41a3c974f378517b229cbe6c816d1`. The per-side timeout is 60 seconds.

## Offline verification

Use the [original setup](BUG2EVAL.md) for the trusted pinned checkout. From the ENDOGEN repository root, run the hash and tamper tests first. The second command executes the stored verifier against each disposable snapshot.

```sh
python -B -m unittest discover -s tests -p test_bug2eval07.py
python -B tools/bug2eval07.py ../bug2eval
```

For optional source reconstruction from a full Git clone, append `--capture ../fresh-question-cases` to the second command and use a nonexistent destination. The capture adapter checks out no files in the working tree. Only trusted snapshots should be executed. No model, autonomous repair or scoring campaign is involved.
