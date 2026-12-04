# ENDOGEN

**v0.9.0 · Local research prototype · Engineering PASS · Scientific qualification HOLD**

Tell ENDOGEN about a preference or a project. Close it, reopen your stream, and put that information to use. The local console selects a saved field for supported tasks. Frozen Qwen generates the value from a bounded numerical bank. A display template labels it as an unverified suggestion. Ordinary chat bypasses memory.

[Run locally](#run-locally) · [Evidence](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Try a conversation

Launch with a fresh stream. This is the project half of the [two-stream demonstration](tools/panel09.py), shortened for interactive use. All details are synthetic.

```text
/scope on
Remember that the venue of project lake is city park.
Remember that my favorite fruit is peach.
Remember that the contact of project lake is robin.
/reset
What is the venue of project lake?
Update the venue of project lake to maybe school.
Correct the venue of project lake to town hall.
/quit
```

The original answer was `city park`. The tentative update prompted clarification. The definite correction replaced the venue. Restart the application with the **same state directory and stream name**. Scope starts off at every launch.

```text
/scope on
What venue did I choose for project lake?
I'm drafting an invitation. Where should we meet for project lake?
Name a public venue. One word.
Where should we meet?
Recommend a fruit I might enjoy.
Forget the venue of project lake.
/reload
Where should we meet for project lake?
Who should I contact for project lake?
```

| Request | Observed behavior |
|---|---|
| Direct venue recall | Saved assertion `town hall` |
| Drafting the invitation | Suggested meeting place `town hall` |
| General venue question | `Library`, identical to untouched Qwen |
| Meeting with no named project | Asked which project |
| Fruit recommendation | Suggested `peach` |
| Meeting after forgetting | Abstained |
| Contact after forgetting the venue | Suggested `robin` |

The other stream used a corrected snack preference to suggest `apple pie` for a packed lunch. Asked to name a salty snack, ordinary Qwen answered `Chips` with or without ENDOGEN.

### When to use this

Use `/scope on` for supported preference, contact, venue, meeting time and design requests. Use `/scope off` to return to ordinary completion. Explicit commands work in either mode. Use `/chat` to ask a general question unconditionally. A reset reloads the bank and retains the current mode. Exiting clears the mode. There is no stored dialogue or pending clarification. Always give a complete new instruction.

The [English grammar](endogen/context09.py) recognizes a limited set of expressions. It can miss paraphrases and cannot establish the truth of a saved assertion. It selects one field at a time. Qwen generates just the value, with no historical text replay or external answer selector. The app does not send invitations, contact people or execute tasks.

### What the run established

Two independent synthetic histories produced four exact direct reads and six exact contextual values. Ten other scored turns correctly avoided memory activation. The fresh first-position upper endpoint was 0.353 nats. The second-position endpoint was 0.061 nats. The original fixed-donor control still exceeds the 0.25-nat requirement. Misplaced memory influence remains an unresolved source of language distortion. [Results](docs/EVIDENCE.md) · [Protocol](docs/PROTOCOL09.md) · [Relevance and loss](docs/RELEVANCE09.md)

ENDOGEN builds on [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). This is a local engineering study with no training, external service or official benchmark score.

## Check the evidence offline

From a full Git clone with Python 3.11+ and NumPy, run the independent recount without loading the model.

```sh
python -B tools/replay09.py --history
python -B tools/bounds07.py
```

[Reproduction guide](docs/REPRODUCE.md) · [Bug2Eval controls](docs/BUG2EVAL09.md) · [Raw results](evidence/v0.9.0/trace.jsonl) · [Resource log](evidence/v0.9.0/resource.json)

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.9 smoke lasted 340.16 seconds and recorded 11.699 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.9.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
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
