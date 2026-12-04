# Explicit question controls · v0.4

The two cases exercise the [question translator](../endogen/ask.py) in isolation. Each failing snapshot contains **one deliberately injected fault** in a disposable copy. The passing snapshot contains the actual unchanged module. These cases measure whether the verifiers catch the specified mistakes. They supply no evidence of a historical defect, open-ended paraphrase understanding, Qwen recall, or preservation under forced exposure.

| Pair | Fault in the failing copy | Protected check |
|---|---|---|
| [ask_binding](../evidence/bug2eval04/ask_binding/metadata.json) | Put the relation before the key in the generated command. | Each of the two supported forms must produce exactly the intended `/query KEY RELATION`. |
| [ask_boundary](../evidence/bug2eval04/ask_boundary/metadata.json) | Process an ordinary question as though it carried `/ask`. | Both unmarked questions must stay ordinary text. The reference must also reject an extra sentence after a marked question. |

The [receipt](../evidence/bug2eval04/receipt.json) records the SHA-256 values of both archives, both module versions and each unchanged verifier. Each failing copy ended with its matching named assertion and exit 1. Each reference exited 0. The protected files stayed identical. No model, network service, training, repair agent or stored conversation was involved.

## Verify locally

Use a trusted, clean [Bug2Eval 0.1.3 checkout](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) pinned to `8b794dec92a41a3c974f378517b229cbe6c816d1` under the [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE). Run these commands from ENDOGEN.

```sh
python -B -m unittest discover -s tests -p test_bug2eval04.py -v
python -B tools/bug2eval04.py ../bug2eval
```

The first command reads archive contracts and tests rejection of altered hashes, protected paths and verdicts without executing snapshots. The second invokes Bug2Eval in temporary workspaces using the same `python -B verify.py` command and 60-second timeout per side. It accepts only the named failure, a successful reference and intact verifier files. Only run trusted code.

The [v0.4 adapter](../tools/bug2eval04.py) reuses the [v0.3 harness](BUG2EVAL03.md) and [original capture API](BUG2EVAL.md). Registries are restored on success or failure. The seven previous case pairs stay separate. To make new local captures, append `--capture ../new-question-pairs` to the second command and choose a new directory. Compressed bytes can depend on the local compression library, so compare the underlying verifier and module hashes across captures.
