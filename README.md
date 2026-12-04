# ENDOGEN

**v0.3.0 local review · Release HOLD · Scientific qualification HOLD**

Teach a frozen Qwen model a small synthetic fact, reset the text context, ask for the value, then revise or forget it. ENDOGEN carries a numerical association bank between queries. Each answer token comes from Qwen's ordinary full-vocabulary head. Plain prose goes straight to the frozen model.

This is an engineering port of [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). It requires explicit commands and a pinned local checkpoint. There is no source conversation replay, model training, network inference or autonomous action.

[Run locally](#run-locally) · [Evidence ledger](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Preservation review

The v0.2.0 application remains the last published version. This branch adds a read-only evaluation lab. The original 32-point numerical check failed once, so there is no v0.3.0 release. The model, memory, authorization boundary, ordered reader and ordinary fallback remain unchanged.

| One repeated synthetic Qwen panel | Result |
|---|---:|
| Current reader / historical raw / B_gate | 12/12 · 9/12 · 12/12 exact |
| Untouched Qwen | 0/12 matching prefixes |
| Correct lengths / replacements / abstentions | 12/12 · 3/3 · 12/12 |
| Automatic prose activations | 0/6 |
| Automatic excess loss / KL | 0 / 0 nats |
| Forced first-position excess loss / KL | +2.346527 / 2.156343 nats |
| Forced second-position excess, raw → current | +2.818139 → +4.055920 nats |

The three contexts all appeared in v0.2.0. The second-position line weights contexts equally over 11 paired trials. On each of the three changed punctuation reads, the displacement that recovered the correct token caused greater loss when deliberately applied to unrelated text. Automatic fallback avoided the displacement on all six prompts. The original 0.25-nat forced-preservation gate remains unresolved.

**Why the release stopped.** The direct full-vocabulary calculations agree on all 40 comparisons. A 32-node integral check missed the registered tolerance on the ellipsis donor. The [failure review](docs/EVIDENCE.md) explains why the diagnostic refinement leaves the original decision intact.

### Run the offline lab

From this local research checkout with NumPy installed, use the following commands. No checkpoint, training or network is needed.

```sh
python -B tools/lab03.py --archive
python -B tools/review03.py
python -B tools/replay03.py --history
```

The first audits prior receipts. The second reports the complete held run. The third verifies the archive and reproduces the rejection. Running the frozen `python -B tools/lab03.py` directly on the new evidence stops at the registered discrepancy. See the [protocol](docs/SMOKE03.md), [offline regression controls](docs/BUG2EVAL03.md) and [replay guide](docs/REPRODUCE.md).

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.2.0 smoke took 394.5 seconds and recorded 11.78 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

For the published v0.2.0 console, run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.2.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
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
/query lake color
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

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. Reserved marker tokens such as a standalone `?`, `.`, `,` or `:` are rejected. The smoke covers `!`, `;` and the single token `...`. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. This interface does not infer when to remember prose.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
