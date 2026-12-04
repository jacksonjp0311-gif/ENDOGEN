# ENDOGEN

**v0.4.0 · Local research prototype · Functional and numerical checks PASS · Scientific qualification HOLD**

Teach a frozen Qwen model a small synthetic fact, reset the text context, ask for the value, then revise or forget it. ENDOGEN carries a numerical association bank between queries. Each answer token comes from Qwen's ordinary full-vocabulary head. Plain prose goes straight to the frozen model.

This is an engineering port of [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). It requires explicit commands and a pinned local checkpoint. There is no source conversation replay, model training, network inference or autonomous action.

[Run locally](#run-locally) · [Evidence ledger](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Ask explicitly or keep ordinary completion

Two new command forms reach the same existing read path. Try `/ask What is the color of maple?` or `/ask Which color does maple have?`. A plain question without `/ask` follows untouched Qwen. Only the documented commands can teach, revise or forget a fact. These are fixed templates.

| Two fresh streams | Matched result |
|---|---:|
| Exact responses with /ask and canonical v0.2 /query | 8/8 each |
| Correct stops, replacements and unchanged bindings | 8/8 · 2/2 · 2/2 |
| Explicit abstentions | 8/8 |
| Automatic activations during ordinary text | 0/6 |
| Untouched Qwen on marked target prefixes | 0/8 |

The two short ordinary questions matched untouched Qwen but yielded only formatting and a thinking marker. This is a check of routing and output parity. It does not establish conversational quality or general memory.

**The reader still disrupts unrelated language under forced exposure.** Four first-position probes averaged +2.537 nats excess loss and eight second-position probes averaged +0.844. Both exceed the 0.25-nat ceiling. Automatic prose excess was zero. The fresh panel represents two contexts, and several measurements reuse the same binding. See the [full results](docs/EVIDENCE.md), [preregistered criteria](docs/PROTOCOL04.md) and [pre-load correction](docs/PRELOAD04.md).

## Check the evidence offline

Use Python 3.11+ with NumPy from the repository root. The first command reproduces the historical v0.3 HOLD. The second applies the prospective policy to archived outputs. The last verifies the fresh results and Git history.

```sh
python -B tools/review03.py
python -B tools/precision04.py --archive
python -B tools/replay04.py --history
```

All 40 archived and 16 fresh distributions passed the prospective precision checks. The two integration orders are compared to an independent direct calculation at the original absolute tolerance. This validates the measurements, including the negative results. [Reproduction guide](docs/REPRODUCE.md) · [Bug2Eval controls](docs/BUG2EVAL04.md) · [Raw results](evidence/v0.4.0/trace.jsonl)

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.4 smoke took 418.4 seconds and recorded 12.07 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.4.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
cd ENDOGEN
# Optional installation in an existing offline Python environment
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation .
python -m endogen --model $QwenGGUF --ggml-lib $GgmlLibrary --state-dir $PrivateState --stream demo
```

Running from source with `python -m endogen` needs no package installation if the dependencies are present. The application does not need the historical B_gate checkpoint. Use only benign, disposable examples. Do not put secrets or personal information in numerical memory.

### Try a revision

```text
/teach maple color pink pink
/teach pearl color red!
/reset
/ask What is the color of maple?
/ask Which color does pearl have?
/replace maple color brown;
/reset
/query maple color
/status
/rollback
/forget maple color
/ask Which color does maple have?
/complete A neat stack of clean
/quit
```

The tested binding returned `pink pink` before revision and `brown;` afterward. Every command starts from a fresh text context. `/reset` reopens and validates the saved state. Restart with the same directory and stream name to reuse the bank. A different stream selects an isolated file.

| Command | Behavior |
|---|---|
| `/teach KEY RELATION VALUE` | Create a binding. Duplicate keys with the same relation reject. |
| `/replace KEY RELATION VALUE` | Atomically replace all ordinals of an existing binding. |
| `/query KEY RELATION` | Generate through the native head, or explicitly abstain on a miss. |
| `/ask What is the RELATION of KEY?` or `/ask Which RELATION does KEY have?` | Read only. Use the exact capitalization and final question mark. |
| `/forget KEY RELATION` | Remove the binding and discard the undo snapshot. |
| `/rollback` | Restore one previous numerical snapshot and consume undo. |
| `/reset`, `/status` | Reopen the stream or inspect byte and conditioning diagnostics. |
| Plain text or `/complete TEXT` | Ordinary greedy Qwen continuation with no memory read. |
| `/help`, `/quit` | Show syntax or exit. |

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. Reserved marker tokens such as a standalone `?`, `.`, `,` or `:` are rejected. The smoke covers `!`, `;` and the single token `...`. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. This interface does not infer when to remember prose.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
