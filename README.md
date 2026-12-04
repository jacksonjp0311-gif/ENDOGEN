# ENDOGEN

**v0.5.0 development snapshot · Release HOLD · Scientific qualification HOLD**

The [published v0.4.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/v0.4.0) remains the rollback point. This local candidate adds two question forms, correction and reload shortcuts, stricter write parsing and per-token diagnostics. The single supervised run timed out before the second stream could be scored. No v0.5 release was published.

Teach a frozen Qwen model a small synthetic fact, reset the text context, ask for the value, then revise or forget it. ENDOGEN carries a numerical association bank between queries. Each answer token comes from Qwen's ordinary full-vocabulary head. Plain prose goes straight to the frozen model.

This is an engineering port of [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). It requires explicit commands and a pinned local checkpoint. There is no source conversation replay, model training, network inference or autonomous action.

[Run locally](#run-locally) · [Evidence ledger](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Ask explicitly or keep ordinary completion

Four explicit question templates reach the same numerical read path. Try `/ask What color is oak?` or `/ask What is oak's color?`. Use `/correct` to revise an existing binding and `/reload` to reopen its stream. A plain question without `/ask` follows untouched Qwen. Only the documented commands can teach, revise or forget a fact. These are fixed templates.

| Completed observations | Result |
|---|---:|
| Exact answers in one stream, v0.5 and matched v0.4 | 4/4 each |
| Correct stops, correction and retained second binding | 4/4 · 1/1 · 1/1 |
| Explicit abstentions | 4/4 |
| Automatic memory activations on scored prose | 0/2 |
| Completed two-step chat controls | 0/2 planned |

Two fresh streams were initialized. Only one contributed recall and prose scores. Its four reads share the same bank. The chat request returned a decoder timeout, and the second chat was never reached. No conversational quality or transfer claim follows from these observations.

**Forced exposure still disrupts ordinary text.** On two prompts, mean excess loss was +4.078 nats with first-position donors and +0.959 with second-position donors. Both exceed 0.25 nats on the observed stream. Automatic excess loss and KL were zero. The independent-context interval is unavailable. See the [evidence ledger](docs/EVIDENCE.md) and [frozen protocol](docs/PROTOCOL05.md).

## Check the evidence offline

Use Python 3.11+ with NumPy from the repository root. The first command reproduces the historical v0.3 HOLD. The second applies the prospective policy to archived outputs. The last verifies the fresh results and Git history.

```sh
python -B tools/review03.py
python -B tools/precision04.py --archive
python -B tools/hold05.py --history
```

All 40 archived and eight available fresh comparisons passed the prospective precision checks. The full-panel verifier rejects the incomplete archive as required. The two integration orders are compared to an independent direct calculation at the original absolute tolerance. This validates the measurements, including the negative results. [Reproduction guide](docs/REPRODUCE.md) · [Bug2Eval controls](docs/BUG2EVAL05.md) · [Raw results](evidence/v0.5.0/trace.jsonl)

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The interrupted v0.5 smoke lasted 592.89 seconds and recorded 10.985 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
# Start in the local research/utility-v0-5 checkout. There is no v0.5 tag.
# Optional installation in an existing offline Python environment
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation .
python -m endogen --model $QwenGGUF --ggml-lib $GgmlLibrary --state-dir $PrivateState --stream demo --explain
```

Running from source with `python -m endogen` needs no package installation if the dependencies are present. The application does not need the historical B_gate checkpoint. Use only benign, disposable examples. Do not put secrets or personal information in numerical memory.

### Try a revision

```text
/teach oak color tan tan
/teach comet color lime!
/reset
/ask What color is oak?
/ask What is comet's color?
/correct oak color purple;
/reload
/query oak color
/status
/rollback
/forget oak color
/ask Which color does oak have?
/complete The musician tuned the
/quit
```

The expected value is `tan tan` before revision and `purple;` afterward. Once forgotten, the explicit question should abstain. Every command starts from a fresh text context. `/reset` reopens and validates the saved state. Restart with the same directory and stream name to reuse the bank. A different stream selects an isolated file.

| Command | Behavior |
|---|---|
| `/teach KEY RELATION VALUE` | Create a binding. Duplicate keys with the same relation reject. |
| `/replace KEY RELATION VALUE` or `/correct KEY RELATION VALUE` | Atomically replace all ordinals of an existing binding. |
| `/query KEY RELATION` | Generate through the native head, or explicitly abstain on a miss. |
| `/ask What is the RELATION of KEY?` or `/ask Which RELATION does KEY have?` | Read only. Use the exact capitalization and final question mark. |
| `/ask What RELATION is KEY?` or `/ask What is KEY's RELATION?` | Read only. Ask about one binding at a time. |
| `/forget KEY RELATION` | Remove the binding and discard the undo snapshot. |
| `/rollback` | Restore one previous numerical snapshot and consume undo. |
| `/reset` or `/reload`, `/status` | Reopen the stream or inspect byte and conditioning diagnostics. |
| Plain text or `/complete TEXT` | Ordinary greedy Qwen continuation with no memory read. |
| `/help`, `/quit` | Show syntax or exit. |

Use one printable ASCII line per request. A tab or hidden separator is rejected before parsing. An ambiguous marked request, unsupported syntax and a missing binding have distinct messages. Plain correction statements never change the bank. With `--explain`, each emitted token shows the numerical read's top token and Qwen's native choice. The diagnostic runs after the choice. Only an independent target can establish correctness.

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. Reserved marker tokens such as a standalone `?`, `.`, `,` or `:` are rejected. The smoke covers `!`, `;` and the single token `...`. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. This interface does not infer when to remember prose.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
