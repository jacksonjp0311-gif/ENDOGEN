# ENDOGEN

**v0.10.0 · Local research prototype · Engineering PASS · Scientific qualification HOLD**

Teach a project detail or preference, close the application, then reopen the stream and ask a new question. A bounded numerical bank carries the authorized records. The frozen Qwen vocabulary head generates the value. The console checks each stored position and labels the answer as an unverified user assertion.

[Run locally](#run-locally) · [Evidence](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Try a conversation

Start a new synthetic stream with `--explain`. This example follows the project history from the [registered demonstration](tools/panel10.py).

```text
/scope on
Remember that the venue of project cedar is office.
Remember that my favorite drink is coffee.
Remember that the contact of project cedar is rose.
Remember that the venue of project cedar is hotel.
Correct the venue of project cedar to apparently school.
/reset
Where is the meeting for project cedar?
Correct the venue of project cedar to main hall.
/quit
```

The duplicate teach was rejected. The tentative correction requested clarification and left the venue as `office`. The definite correction replaced it. Restart with the same state directory and stream. The application opens with conversational scope off.

```text
/scope on
Remind me of the venue for project cedar.
I am sending invitations for project cedar. Which venue should I list?
Name a concert venue. One word.
Which venue should I list?
Suggest a drink I would like.
Forget the venue of project cedar.
/reload
Where should we meet for project cedar?
Who should I contact for project cedar?
```

| Turn | Observed response | Decision reason |
|---|---|---|
| Direct venue question | Saved assertion `main hall` | `saved_direct` |
| Drafting invitations | Suggested meeting place `main hall` | `saved_contextual` |
| General concert question | `Madison`, matching untouched Qwen | `independent_chat` |
| Venue with no named project | Asked for clarification | `clarification_required` |
| Drink suggestion | `coffee` | `saved_contextual` |
| Deleted venue | Abstained | `missing` |
| Remaining contact | `rose` | `saved_contextual` |

Both the application and untouched Qwen answered the concert question with just `Madison`. This was ambiguous and counted as a quality miss.

### How to keep control

- Use `/scope on` to enable the limited [English grammar](endogen/intent10.py). Use `/scope off` to restore raw prose completion. Slash commands work in both modes. `/chat` always bypasses memory.
- Give one complete directive at a time. A clarification leaves no pending operation. Only explicit directives can change durable state. `/rollback` consumes one retained snapshot. Forgetting removes undo.
- Run with `--explain` or `--json` to see authorization, relevance, retrieval, validation, response and reason. A successful validation verifies the read structure. A user-supplied assertion can still be incorrect.
- If a requested record is missing, the application abstains. If a later position fails validation, it withholds the entire answer. Ordinary conversation stays available independently.

The interface maps supported requests to one field at a time. A fixed label introduces the native value. It cannot interpret arbitrary language, combine facts into a plan or send an invitation. It keeps no transcript. Use trusted synthetic inputs only.

### What the run established

Three independent histories produced six exact direct answers and nine exact task values. Fifteen ineligible turns caused no memory activation. The matched v0.9 reader produced the same three revised sequences and the same nine forced distributions. The original fixed-donor control and both fresh positions failed the 0.25-nat requirement. Simulating a misplaced read raised target loss by 2.437 nats on average and 7.021 nats in the worst of three cases. [Full results and limitations](docs/EVIDENCE.md) · [Protocol](docs/PROTOCOL10.md) · [Mathematics](docs/MATHEMATICS.md)

ENDOGEN builds on [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). This release uses no training, external inference, autonomous actions or official benchmark scores.

## Check the evidence offline

From a full Git clone with Python 3.11+ and NumPy, run the independent recount without loading the model.

```sh
python -B tools/replay10.py --history
python -B tools/bounds07.py
```

[Reproduction guide](docs/REPRODUCE.md) · [Bug2Eval controls](docs/BUG2EVAL10.md) · [Raw results](evidence/v0.10.0/trace.jsonl) · [Resource log](evidence/v0.10.0/resource.json)

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.10 smoke lasted 471.92 seconds and recorded 12.254 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.10.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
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
