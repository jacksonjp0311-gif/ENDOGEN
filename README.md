# ENDOGEN

**v0.1.0 · Local research prototype · Qualification HOLD**

Teach a frozen Qwen model a small synthetic fact, reset the text context, ask for the value, then revise or forget it. ENDOGEN carries a numerical association bank between queries. Each answer token comes from Qwen's ordinary full-vocabulary head. Plain prose goes straight to the frozen model.

This is an engineering port of [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). It requires explicit commands and a pinned local checkpoint. There is no source conversation replay, model training, network inference or autonomous action.

[Run locally](#run-locally) · [Evidence ledger](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## What worked and what failed

| Local Qwen smoke | Result |
|---|---:|
| Exact ordered answers | 6/8 |
| Correct output lengths | 8/8 |
| Revised values | 2/2 |
| Explicit misses and deleted keys that abstained | 8/8 |
| Unrelated prompts that activated memory | 0/4 |
| Mean automatic excess loss / KL | 0 / 0 nats |
| Mean forced excess loss / KL | +2.281 / 2.339 nats |

These are **two synthetic contexts** with repeated questions. Both content errors involved the same exclamation mark. Historical B_gate answered 8/8 here, untouched Qwen 0/8 on the same reset prompts. The original raw reader's 1,630/1,632 score belongs to a different [IWT experiment](evidence/iwt-reference.json). The independent 0.25-nat forced preservation gate remains failed. No general memory, superiority or production claim follows.

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. Peak RAM from the first smoke is unverified.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone https://github.com/jacksonjp0311-gif/ENDOGEN.git
cd ENDOGEN
# Optional installation in an existing offline Python environment
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation .
python -m endogen --model $QwenGGUF --ggml-lib $GgmlLibrary --state-dir $PrivateState --stream demo
```

Running from source with `python -m endogen` needs no package installation if the dependencies are present. The application does not need the historical B_gate checkpoint. Use only benign, disposable examples. Do not put secrets or personal information in numerical memory.

### Try a revision

```text
/teach robin color blue blue
/teach lake color green!
/reset
/query robin color
/replace robin color gold
/reset
/query robin color
/status
/rollback
/query robin color
/forget robin color
/query robin color
/complete A neat stack of clean
/quit
```

The tested stream returned `blue blue` before revision and `gold` afterward. Every command starts from a fresh text context. `/reset` reopens and validates the saved state. Restart with the same directory and stream name to reuse the bank. A different stream selects an isolated file.

| Command | Behavior |
|---|---|
| `/teach KEY RELATION VALUE` | Create a binding. Duplicate keys with the same relation reject. |
| `/replace KEY RELATION VALUE` | Atomically replace all ordinals of an existing binding. |
| `/query KEY RELATION` | Generate through the native head, or explicitly abstain on a miss. |
| `/forget KEY RELATION` | Remove the binding and discard the undo snapshot. |
| `/rollback` | Restore one previous numerical snapshot and consume undo. |
| `/reset`, `/status` | Reopen the stream or inspect byte and conditioning diagnostics. |
| Plain text or `/complete TEXT` | Ordinary greedy Qwen continuation with no memory read. |
| `/help`, `/quit` | Show syntax or exit. |

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. This interface does not infer when to remember prose.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

## Verify without model weights

```sh
python -B tools/replay.py
```

This standard-library check validates the public manifest, reset record, marked targets, raw predictions, forced donor matches and paired scores. The [reproduction guide](docs/REPRODUCE.md) covers regression tests, archived IWT verification, the optional local model smoke and known resource limitations.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
