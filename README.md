# ENDOGEN

**v0.8.0 · Local research prototype · Engineering PASS · Scientific qualification HOLD**

Teach a preference or project detail, reset the conversation and ask for it in different words. ENDOGEN stores numerical associations in a private local stream. The frozen Qwen vocabulary head generates each token. Saved assertions are labeled unverified. Ordinary chat has no access to the bank.

[Run locally](#run-locally) · [Evidence](docs/EVIDENCE.md) · [Architecture](docs/ARCHITECTURE.md) · [Mathematics](docs/MATHEMATICS.md) · [Provenance](docs/PROVENANCE.md) · [Reproduction](docs/REPRODUCE.md)

## Try a conversation

Start with a new stream. Scope is off until you opt in. This short version of the [registered demo](tools/panel08.py) uses a fictitious preference.

```text
/scope on
Remember that my favorite drink is green tea.
/reset
What is my favorite drink?
What is my favorite?
Update my favorite drink to lemon tea.
/reset
Which drink do I prefer?
Forget my favorite drink.
What is my favorite drink?
/scope off
```

The first answer was `green tea`. The incomplete question prompted clarification. The complete update changed the next answer to `lemon tea`. After forgetting, the query reported no match. For the reload check the study also opened a new session after the second reset and opted in again. A reset keeps scope active within one session. Exiting clears the opt-in.

### A project assertion and an ordinary question

```text
/scope on
Remember that the color of project sky is red red.
Update the color of project sky to purple!
What color did I save for project sky?
What color is the daytime sky? One word.
/scope off
/chat Name one planet.
```

The project lookup returned `purple!` with the label “Saved in this stream (unverified)”. The daytime-sky question went to Qwen, which answered `Blue`. The separate planet chat returned `Mars`. Both ordinary responses matched untouched Qwen on the same prompts. Model responses have no guarantee of factual correctness.

Use `/scope` to inspect the mode. The parser recognizes a small set of English patterns, including “What did I save as my favorite drink?” and “What is project sky's color?”. Use the full subject each time. A duplicate teach cannot replace a record. Ambiguous requests leave no pending action. Use `/chat` for an ordinary question even when the wording resembles a memory request. The console retains no conversational transcript or inferred preferences.

### What was measured

Two fresh synthetic histories yielded four exact two-token answers, four correct stops, two successful revisions and deletions, two clarifications, two duplicate rejections and four correct abstentions. Four short chats and two prose controls matched untouched Qwen. These are repeated measurements within **two independent contexts**.

The original fixed-donor control still fails. Applying a real memory displacement to unrelated prose raised mean target loss by 2.347 nats. Its paired upper endpoint exceeded the 0.25-nat ceiling. [Full results and limitations](docs/EVIDENCE.md) · [Protocol](docs/PROTOCOL08.md) · [Distribution bounds](docs/BOUNDS07.md)

This engineering port of [Interior Web Transformer v3.3](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526) uses a pinned local checkpoint. There is no training, source conversation replay, network inference or autonomous action.

## Check the evidence offline

From a full Git clone with Python 3.11+ and NumPy, run the independent recount without loading the model.

```sh
python -B tools/replay08.py --history
python -B tools/bounds07.py
```

[Reproduction guide](docs/REPRODUCE.md) · [Bug2Eval controls](docs/BUG2EVAL08.md) · [Raw results](evidence/v0.8.0/trace.jsonl) · [Resource log](evidence/v0.8.0/resource.json)

## Run locally

The tested setup used Windows x64, Python 3.12.10, PyTorch 2.15.0+cpu, NumPy 2.5.4 and tokenizers 0.23.3. Use a trusted local environment with the [exact Qwen3.6-35B-A3B Q4_K_M file and GGML base library](docs/PROVENANCE.md#source-sha-256). Both hashes are checked before loading. Other files and builds are unsupported. Neither weights nor native binaries are distributed. Expect a large CPU working set and several seconds per generated token. The v0.8 smoke lasted 334.08 seconds and recorded 12.706 GiB sampled peak worker-tree RSS. This measurement does not establish a minimum RAM requirement.

Run from a checkout with dependencies already available, or install from an offline wheel directory. For PowerShell, set the three paths to your local files and a private state directory outside the repository.

```powershell
git clone --branch v0.8.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git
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

Names must each be one alphabetic token with a leading space. Values must fit 1–4 tokens including punctuation. Reserved marker tokens such as a standalone `?`, `.`, `,` or `:` are rejected. The v0.7 smoke covers repeated words, `!` and the single token `...`. The stream holds 61 token slots. Use `--tokens 1` through `--tokens 16` for prose and `--json` for line-delimited responses. Malformed commands fail explicitly. The natural grammar permits a single final sentence period. Use explicit commands for literal values. Batch mode returns a nonzero exit on a rejection or clarification, including the deliberate ambiguity in the demo.

**Persistence costs.** The serialized active bank uses 515,684 bytes. A current-only disk file takes 515,765 bytes and undo raises it to 1,031,449 bytes. The file is neither encrypted nor a secure erasure mechanism. Keep it private.

[Version history](CHANGELOG.md) · [MIT license](LICENSE)
