# Functional regressions · v0.5.0

The [offline adapter](../tools/bug2eval05.py) uses the [same protected-verifier contract](BUG2EVAL.md) as the original five pairs and the [v0.3](BUG2EVAL03.md) and [v0.4](BUG2EVAL04.md) additions. Two new pairs reproduce confirmed historical failures in reduced source. Three other pairs deliberately alter the current translator to check the sensitivity of its tests. Keep the two evidence types separate.

## Confirmed historical failures

| Pair | Provenance and verification scope |
|---|---|
| [Comparator digest](../evidence/bug2eval05/preload_digest/metadata.json) | The [original pre-load check](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/f36492597c97693b6d7a9f59b9e23de4e9f1a155/tools/smoke04.py) called `hashlib.sha256` after importing only `sha256`. The [correction](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/a8c1d1ea5627415a0f42dbddd65c77331f460e1b/tools/smoke04.py) called the imported name. The protected verifier reproduces the exact missing name and checks acceptance and rejection with two benign byte strings. The test uses the original hash import, function header and digest guard. It never loads or requests a comparator, checkpoint or native library. The [original receipt](PRELOAD04.md) stays intact. |
| [Write separators](../evidence/bug2eval05/write_separator/metadata.json) | The [v0.4 parser](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf/endogen/relevance.py) split the input before checking the separator. A tab, embedded newline or nonbreaking space between key and relation reached the same teach command as a regular space. The [new line check](../endogen/line.py) runs before parsing. A valid single command ending in CRLF still works. The verifier calls the real reduced parser with a three-word tokenizer, the original role matcher and marker data, and a four-token capacity per value. This fixture stops at command acceptance. It does not write a bank. |

The adapter extracts the relevant syntax-tree definitions with their source lines and checks the pinned Git originals at capture. It assembles small self-contained Python modules so the archive needs neither interpreter-specific paths nor model dependencies. The replay checks pinned historical hashes and exact reconstructed source bytes. See the [receipt](../evidence/bug2eval05/receipt.json) for module, verifier and archive SHA-256 values. Historical excerpts omit unrelated startup and model code.

## Injected controls

Each failing module is a disposable one-site change to [dialog.py](../endogen/dialog.py). Each reference module matches its source file byte for byte.

- [Correction authority](../evidence/bug2eval05/correct_authority/metadata.json) catches a correction translated to a new teach command. The verifier requires replacement semantics, including exact preservation of punctuation and repeated words. Rejection of a missing binding is exercised through the real session tests.
- [Ambiguous read](../evidence/bug2eval05/ambiguous_read/metadata.json) catches a translator that answers the first of two questions without resolving ambiguity.
- [Unmarked input](../evidence/bug2eval05/unmarked_input/metadata.json) catches an ordinary question converted to an authorized read without the explicit marker.

## Reproduction and decision

Use a trusted clean [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) at that commit under its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE). Run from the ENDOGEN checkout.

```sh
python -B -m unittest discover -s tests -p test_bug2eval05.py
python -B tools/bug2eval05.py ../bug2eval
```

The first command checks integrity and rejects altered archives, provenance labels and verdicts. The second runs both sides of all five pairs in disposable directories. Each failing side produced the required named assertion with exit code 1, each reference exited 0 and all protected verifiers remained intact. The command is always `python -B verify.py`, with a 60-second timeout per side. This is source execution, so use only trusted snapshots.

For optional recapture from a full Git clone append `--capture ../fresh-v05-pairs` to the second command and use a new directory. Metadata dates and compressed bytes may vary. Compare the underlying verifier and source hashes. No agent, repair solver, training or live model is involved. Human review is required to accept changes. Passing these controls establishes neither general conversational utility nor the independent forced-preservation criterion.
