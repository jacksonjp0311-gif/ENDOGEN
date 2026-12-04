# ENDOGEN

**v0.11.0 · Local research prototype · Engineering PASS · Scientific HOLD**

Teach a project fact, correct it and restart the application. A bounded numerical bank carries the authorized facts across processes. The frozen Qwen vocabulary head generates each answer from a new context. The console attributes saved values to the user and can leave memory out of ordinary conversation.

[Run locally](#run-locally) · [Grammar](docs/GRAMMAR11.md) · [Recovery](docs/STATE11.md) · [Evidence](docs/EVIDENCE.md) · [Release checklist](docs/READINESS11.md)

## Preview without a model

From a checkout with Python 3.11+, run `python -m endogen.preview`. Try these lines.

```text
/scope on
Remember that the venue of project stone is school.
Which venue should I list?
Where should we meet for project stone?
/chat Name a wedding venue. One word.
/quit
```

The preview shows a proposed teach, a request for clarification, a contextual query and a chat bypass. It opens no bank and writes no facts. It cannot check token eligibility or predict a generated answer. The installed command is `endogen-preview`.

## Try a conversation

Launch the [live console](#run-locally) with `--explain` and a new synthetic stream. This example follows one [registered history](tools/panel11.py).

```text
/scope on
Remember that the venue of project stone is school.
Remember that my favorite tea is mint.
Remember that the contact of project stone is jane.
Remember that the venue of project stone is library.
Correct the venue of project stone to likely park.
/reset
Where is the meeting for project stone?
Correct the venue of project stone to concert hall.
/quit
```

The duplicate teach was rejected and the tentative change prompted clarification. The venue was still `school`. The definite correction then replaced it. Relaunch with the same state directory and stream. Conversational scope starts off.

```text
/scope on
Remind me of the venue for project stone.
I'm sending invitations for project stone. Which venue should I list?
Name a wedding venue. One word.
Which contact should I list?
Suggest a tea I would like.
Forget the venue of project stone.
/reload
Where should we meet for project stone?
Who should I contact for project stone?
```

| Turn | Recorded result |
|---|---|
| Direct venue question and invitations | Saved assertion and suggested meeting place both gave `concert hall`, labeled unverified |
| General wedding question | Untouched Qwen and ENDOGEN both returned `"Chateau"` |
| Unspecified contact | Asked for clarification |
| Tea suggestion | `mint` |
| Deleted venue | Abstained |
| Remaining contact | `jane` |

There is no transcript, autonomous learning, external action or planner. Each task request returns one value with an attribution. Use `/chat` to bypass memory explicitly. Scope off keeps slash commands available. Use only synthetic data. **Numerical state is not encrypted. Logical deletion cannot guarantee secure erasure.**

## What is ready

The supervised local workflow passed its engineering checks. **v1.0 remains on hold.** The parser matched all 1,380 turns across 60 constructed histories using symbolic stores. A separate, single Qwen run covered only three fresh histories. It produced 15/15 exact unrestricted answers and stops, six abstentions and zero activations on 15 ineligible turns. These counts cannot establish general conversational reliability.

Nine matched v0.10/v0.11 donor transfers gave identical logits. The reader has no measured preservation gain. The historical fixed-donor upper endpoint remains +4.243 nats against the 0.25-nat ceiling. See [all four exposure conditions](docs/EVIDENCE.md) and [mathematical limits](docs/MATHEMATICS.md).

## Check the evidence offline

Use a full Git checkout with Python and NumPy. Neither command loads Qwen.

```sh
python -B tools/parser11.py
python -B tools/replay11.py --history
```

[Reproduction](docs/REPRODUCE.md) · [Protocol](docs/PROTOCOL11.md) · [Architecture](docs/ARCHITECTURE.md) · [Bug2Eval](docs/BUG2EVAL11.md) · [Raw events](evidence/v0.11.0/trace.jsonl) · [Resource log](evidence/v0.11.0/resource.json)

ENDOGEN builds on [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). All new examples are synthetic. No official benchmark score is claimed.

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.11 smoke lasted 477.31 seconds and recorded 12.627 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.11.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
cd ENDOGEN
# Optional installation in an existing offline Python environment
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation .
python -m endogen --model $QwenGGUF --ggml-lib $GgmlLibrary --state-dir $PrivateState --stream demo --explain
```

Running from source with `python -m endogen` needs no package installation if the dependencies are present. The application does not need the historical B_gate checkpoint. Use only benign, disposable examples. Do not put secrets or personal information in numerical memory.

### Explicit command reference

```text
/teach grass color gold gold
/reset
/ask Can you tell me the color of grass?
/ask What color is grass, snow?
/revise grass color = violet!
/reload
/ask What's the color of grass?
/chat What color is grass? One word.
/forget grass color
/reload
/query grass color
/status
/quit
```

The explicit memory answers should be `gold gold` and then `violet!`. The question with two keys illustrates clarification. The final lookup should abstain. Every command starts from a fresh text context. `/reset` reopens and validates the saved state. Restart with the same directory and stream name to reuse the bank. A different stream selects an isolated file.

| Command | Behavior |
|---|---|
| `/teach KEY RELATION VALUE` | Create a binding. Duplicate keys with the same relation reject. |
| `/replace KEY RELATION VALUE` or `/correct KEY RELATION VALUE` | Atomically replace all ordinals of an existing binding. |
| `/revise KEY RELATION = VALUE` | Explicit replacement. Use spaces around the equals sign. |
| `/query KEY RELATION` | Generate through the native head, or explicitly abstain on a miss. |
| `/ask What is the RELATION of KEY?` or `/ask Which RELATION does KEY have?` | Read only. Use the exact capitalization and final question mark. |
| `/ask What RELATION is KEY?` or `/ask What is KEY's RELATION?` | Read only. Ask about one binding at a time. |
| `/ask Can you tell me the RELATION of KEY?` or `/ask What's the RELATION of KEY?` | Extra spaces are accepted within marked questions. |
| `/forget KEY RELATION` | Remove the binding and discard the undo snapshot. |
| `/rollback` | Restore one previous numerical snapshot and consume undo. |
| `/reset` or `/reload`, `/status` | Reopen the stream or inspect byte and conditioning diagnostics. |
| `/chat TEXT` | One user turn with the pinned chat template. No stored history or memory access. |
| Plain text with scope off or `/complete TEXT` | Ordinary greedy Qwen continuation with no memory read. |
| `/help`, `/quit` | Show syntax or exit. |

Use one printable ASCII line per request. Chat allows 1–52 ordinary message tokens, up to 512 characters, without angle brackets or the reserved padding prefix. Its 1–16 token generation limit is set by `--tokens`. Longer answers may be truncated. A tab or hidden separator is rejected before parsing. An ambiguous marked request, unsupported syntax and a missing binding have distinct messages. Only supported explicit directives authorize changes. With `--explain`, each emitted token shows the numerical read's top token and Qwen's native choice. The diagnostic runs after the choice. Only an independent target can establish correctness.

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. Reserved marker tokens such as a standalone `?`, `.`, `,` or `:` are rejected. The v0.7 smoke covers repeated words, `!` and the single token `...`. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. A natural directive can end with a single sentence period. `Correct my favorite snack to apple pie.` requires an existing binding. Conditional and uncertain expressions recognized by the grammar ask for clarification. Use explicit commands for literal values. Batch mode returns a nonzero exit on a rejection or clarification, including the deliberate ambiguity in the demo.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
