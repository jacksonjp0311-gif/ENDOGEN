# Architecture and trust boundary

## v0.11 · Inspect intent and protect recovery

The [preview](../endogen/preview.py) and [live console](../endogen/console.py) share [line validation, opt-in and change authorization](../endogen/routing11.py). The preview has no tokenizer, state directory, model handle or ability to issue a live command. It prints the proposed action, including any typed value. Avoid recording sensitive input. Its process remembers just the scope switch.

The live path retains the checked session. The [grammar](GRAMMAR11.md) converts a supported turn into one explicit command. A new lexical guard returns clarification for several tentative changes. The live command dispatcher enforces message and token restrictions. The numerical engine checks admission and validates each addressed position before displaying a native answer. Direct recall and contextual use differ in attribution. Chat bypasses lookup. No response or suggestion is ever submitted as another command.

Previously rollback could commit a well-framed but internally invalid undo payload before decoding failed. The session now passes its decoder into the locked compare-and-restore operation. Current state must match the expected bytes, the predecessor must exist and decoding must succeed **before** replacement. The on-disk format, undo depth and ordinary write protocol are unchanged. This check applies to the application session. Lower-level byte-store callers must supply a validator to get schema checks. See [recovery and threat model](STATE11.md).

## v0.10 · Contain faults before releasing an answer

| Boundary | Decision | Failure behavior |
|---|---|---|
| Consent | Validate a complete printable line. Only explicit commands or opt-in definite directives can request a change. | Ask for a complete instruction. No pending edit. |
| Relevance | Choose a supported task, direct query, explicit change or ordinary conversation using the current line. | Clarify a recognized unresolved reference before looking up any key. |
| Retrieval | Reopen the checked numerical snapshot for this stream. Validate the binding witness, ordinal structure, address and confidence. | Missing or quarantined records abstain. Corrupt files raise a visible error. |
| Validation | Solve every enrolled ordinal, require finite nonzero directions, and buffer the native response through the structural stop. | Withhold a partial answer on a failed later solve or a nonfinite generation. |
| Delivery | Release the complete native value with a fixed unverified attribution, or use untouched Qwen for ordinary questions. | Missing facts never fall through to a plausible guess. |

The public console uses [intent assessment](../endogen/intent10.py) and a [checked session](../endogen/lifecycle10.py) around the unchanged [v0.9 session](../endogen/engine.py). Python callers wanting the checked path should construct `endogen.lifecycle10.Session` and use `endogen.console.dispatch`. The original `engine.Session` remains available for controlled comparisons. The CLI and JSON output expose a six-field lifecycle receipt alongside the original stage trace. The validation label `verified` means internal numerical and structural checks succeeded. It cannot authenticate the user's assertion or establish that a generated value is correct.

In the old lookahead, an unsuccessful next read could resemble a legitimate end. The new session checks the enrolled ordinals against the numerical witnesses before generation. Its temporary binding contains at most four validated solve results and disappears after the turn. The inherited head and reader still use only the current ordinal and actual generated prefix. No extra identifier, text or metadata is written to the envelope. Temporary tensors and buffered full logits add transient RAM during retrieval. The declared state size refers only to serialized numerical memory.

The [fault tests](../tests/test_lifecycle10.py) simulate confidence loss on the second position, nonfinite retrieval and a late nonfinite displacement. These injected failures are separate from the [observed parser defects](BUG2EVAL10.md). Transactions use the existing atomic file envelope. A rejected duplicate, uncertain directive or incomplete read cannot publish a partial value. A numerical rejection that quarantines a binding can still update the quarantine mask under the inherited policy. An existing undo snapshot allows one rollback. Successful forget removes the undo payload and cannot be reversed from the console. Filesystem copies are outside this contract.

Use `--explain` to inspect decisions such as `saved_contextual`, `independent_chat`, `clarification_required`, `exists` and `missing`. Explicit commands remain literal. The finite natural-language grammar can miss ambiguous wording. Only use trusted, synthetic inputs. The following sections describe the inherited design and version-specific behavior.

## v0.9 · One user-controlled scope, four conversational decisions

```text
Validated line
  ├─ /scope                    → inspect or change a session-only opt-in
  ├─ other slash command       → inherited explicit dispatcher
  ├─ scope off                 → ordinary raw continuation
  └─ scope on
       ├─ definite instruction → checked teach, replace or forget transaction
       ├─ named lookup         → direct read
       ├─ supported task       → one mapped read and a suggestion label
       ├─ unresolved request   → clarification with no pending action
       └─ ordinary question    → independent single-turn chat
```

The [router](../endogen/context09.py) chooses a pair of fields using only the current line. “Where should we meet for project lake?” uses the field `lake venue`. “Name a public venue” has a similar subject but no personalized task. “Where should we meet?” lacks the project and prompts clarification. A missing supported key abstains, even when Qwen could make a plausible guess.

A direct read and a contextual read share the same address, bank, residual displacement and full vocabulary head. The human display uses a fixed lead such as “Suggested meeting place from your saved assertion (unverified)”. Only the value is natively generated. JSON preserves `source`, distinguishes `intent` values `direct` and `contextual`, and provides a `use` label on supported task requests. The lead never enters the model. There is no second generated explanation, automatic planning, action execution, multi-fact synthesis or transcript search.

The preference grammar covers suggestions for common items such as snacks, books and drinks. Named projects support a meeting venue, contact, time, color and a short list of design fields. Different fields can coexist. The grammar has finite coverage. Some unknown paraphrases can still reach general chat or require clarification. A lexical guard rejects recognized hedges on natural teaches and corrections. This cannot certify arbitrary English intent. Use explicit slash commands for literal values, and use `/chat` to exclude memory. Never use untrusted or sensitive inputs.

A process restart drops scope and all decoder state. The [test coordinator](../tools/smoke09.py) waits for the first model process to exit, checks the two bank files and empty locks, then starts the new model process under the same resource supervisor. No prior answer, donor or prompt is passed as a read argument. Both workers write synthetic diagnostics outside the state directory. Only the second process computes fresh forced probes, from its own live reads after generation. The launcher's audit records and read-only checkpoint are shared infrastructure. The shared Python test module includes the scripted teaching lines, which the second phase does not dispatch. This checks the application path with trusted code, without claiming isolation from malicious code on the host.

## v0.8 conversational scope

The [console](../endogen/console.py) validates a whole line before checking the session's opt-in flag. A new session starts off, even on an existing stream. Switching the mode changes no saved records. Slash commands use the [v0.7 dispatcher](../endogen/cli.py) in both modes. The only extra mode control is `/scope [on|off]`. A reset clears model context and reopens the state file while retaining the user's setting for this session.

| In-scope line | Decision before the engine runs |
|---|---|
| Remember that my favorite drink is green tea. | Teach the pair `favorite drink` only if absent |
| Update the color of project sky to purple! | Replace the pair `sky color` only if present |
| What color did I save for project sky? | Query that pair, mark an answer as an unverified assertion or abstain on a miss |
| What is its color? | Ask for a full subject. No pending operation, bank access or forward |
| Forget my favorite drink. | Delete the binding and clear undo |
| What color is the daytime sky? One word. | Route to the ordinary single-turn template without looking up a key |

The [translator](../endogen/scope08.py) recognizes a small English grammar. It lowercases single-word fields and project names. Personal preferences use the key `favorite`, so that name is reserved for natural project requests. There is one address space per stream. Slash commands can intentionally access the same bindings. This mode is an input convention, never an access control boundary. Use separate private streams for separate work.

A single trailing period ends a directive. Value suffixes include `!`, `;` and `...`. Multi-action text, recognized unresolved references and unsupported memory-like questions can request clarification. The vocabulary of hints is finite, so unrelated requests mentioning e.g. “my” may also require explicit `/chat`, and unrecognized references can reach ordinary Qwen. No chat reply is interpreted as an instruction. A saved assertion has source `remembered_assertion`. A model completion has source `frozen_model`. Neither is independently fact-checked. Clarification never guesses an antecedent or remembers a partial command.

Only the local session flag is new. The process discards it on exit. No transcript, pending referent, extra file field, role model or additional lookup index is stored. The inherited paths below describe the default scope-off behavior. In scope, ordinary lines are framed as chat. `/complete` always selects raw continuation.

ENDOGEN is a local, single-owner Python console for **synthetic records**. There is no general-purpose agent loop, remote inference, retrieval service, tool calling or background training. The frozen Qwen decoder has no retained conversation.

```text
Console → whole-line validation → explicit command parser
             │
             ├─ /chat → validated single-user template → independent Qwen completion
             │
             ├─ ordinary text → fresh Qwen forward → ordinary vocabulary head
             │
             ├─ teach / replace / forget
             │       ↓
             │  checked fields → embedding addresses + observed output rows
             │       ↓
             │  candidate active set → validation → atomic stream file
             │
             └─ query → current fields + numerical stream
                           ↓
                      fingerprint, address and confidence checks
                           ├─ miss → explicit abstention
                           └─ hit → ridge read → bounded raw displacement
                                      + fresh current-prefix residual
                                             ↓
                                final RMS and unrestricted Qwen head
                                             ↓
                           next ordinal exists? → advance with actual winner
                                      otherwise → finish
```

The sole change in v0.2.0 inference is the choice between two existing bounded displacement sizes on a hit. The [reader](../endogen/reader.py) checks full-vocabulary competition on the raw axis before accepting the shared size. The historical policy remains available as `RawReader` in the comparison harness. Neither B_gate nor Bug2Eval runs in the application.

## v0.7 request handling

The [stateless translator](../endogen/requests07.py) runs after whole-line validation. It normalizes extra ASCII spaces only within marked questions. Two additional question templates translate to the existing key and relation fields. The new `/revise KEY RELATION = VALUE` form uses replace-only admission. A missing binding cannot be created by a correction. `/forget KEY RELATION` still requires both fields and consumes undo. Unmarked prose and chat stay on Qwen even if they mention an enrolled key.

An ambiguous question or incomplete command produces a diagnostic and suggested syntax. The user must send a complete new command. No partial write, modal confirmation, remembered selection or pending value survives a clarification. The parser only recognizes specified patterns. It cannot detect every semantic ambiguity.

| Observation | What it establishes |
|---|---|
| Address match, accepted admission and a solved numerical read | The requested stream supplied a vector |
| Bank-only top token compared with a test target offline | A diagnostic readout recovered or missed that ordinal |
| Actual native sequence and structural stop | The emitted answer and length can be checked independently |
| Explicit miss | The query abstained without guessing |
| Ordinary chat and prose | The live path bypassed retrieval. Matched controls test every generated prefix and full logit vector |

The [offline verifier](../tools/bounds07.py) has no connection to generation. It never clips logits, adjusts read strength or chooses a candidate. No alternative reader was installed. Returning to v0.6 requires no migration.

## Single-turn chat and execution boundaries in v0.6

The [chat adapter](../endogen/chat.py) implements one rendering of the pinned GGUF template. It verifies the template digest, tokenizer family, BOS policy, end tokens and special spellings. The only message is the current user line. The assistant generation prompt includes the template's empty thinking block. No historical messages, tools, system role or bank reads enter the prompt. The fixed template tokens surround 1–52 ordinary BPE tokens. A message must be printable ASCII, up to 512 characters, without angle brackets or the reserved padding prefix. An unsupported template or malformed request fails closed. A command-looking phrase inside a chat message is inert text.

The existing ordinary completion path greedily chooses each unrestricted token and stops on the configured limit, EOS or padding. The display removes a final end marker. JSON retains the token sequence. Session creation still initializes or validates the selected stream. A chat operation never fetches a binding. The CLI's ordinary unmarked prose behavior stays unchanged.

The [test supervisor](../tools/monitor06.py) is separate from the application. It tracks the worker tree and writes an atomic rolling resource checkpoint. The [worker](../tools/smoke06.py) flushes and syncs each trace record. These are offline synthetic evaluation artifacts. They are never read by the application. A rolling receipt can establish partial progress but cannot reconstruct transient state after a crash. An existing output directory and a recorded case both prevent accidental reuse. A failed attempt needs human review.

## Console boundary in v0.5

The unit of authorization is one input line. [Whole-line validation](../endogen/line.py) accepts printable ASCII with an optional terminal LF or CRLF. It rejects embedded controls, tabs and nonbreaking spaces before splitting fields. A pasted multi-line console transcript still consists of separate commands. Use trusted input only. This is a single-owner command interface, with no authentication or access control between local users.

The [dialogue layer](../endogen/dialog.py) adds `/ask What color is oak?` and `/ask What is oak's color?` to the two earlier patterns. It translates `/correct` to replace-only and `/reload` to reset. It never extracts writes from ordinary conversation. An explicit multi-question or recognized alternative is reported as ambiguous. Unsupported syntax stops before a numerical lookup. A well-formed miss abstains. Neither path asks Qwen to guess a stored fact.

[Stage events](../endogen/stages.py) last for one request. Use `--explain` for the console or `--json` to inspect structured results. Skipped stages carry no outcome. The caller controls any logging of these outputs.

| Stage | What the observation means |
|---|---|
| Parse | Recognized operation, unsupported syntax or detected ambiguity |
| Address | Membership check against the current stream |
| Admission | Accepted, rejected or abstained, with a reason when available |
| Retrieval | The numerical solve ran, or confidence prevented use |
| Expression | The full head produced a token. The bank-only top token provides a separate diagnostic |
| Stopping | The actual ordinal boundary decision |
| Fallback | Ordinary text bypasses memory. Marked reads never fall through to a model guess |

After the native decision, a separate head projection scores the recovered vector alone. This adds computation even when the human display is off. Neither the diagnostic winner nor a target enters the next prefix. Agreement can still be wrong. Correctness is scored only on synthetic fixtures with independent target IDs. No diagnostic or prompt is added to the numerical stream file.

## Explicit question forms in v0.4

The console accepts exactly two new question forms. `/ask What is the color of maple?` and `/ask Which color does maple have?` both generate the existing command `/query maple color`. The [translator](../endogen/ask.py) requires the case-sensitive complete pattern and alphabetic fields. Existing field tokenization and reserved-marker rules still apply. No write is authorized by a question. A malformed explicit request produces an error, and a missing binding abstains. Plain questions without the slash stay on ordinary Qwen even if they name a stored key. This is template translation, with no open-ended semantic parser.

The [console](../endogen/cli.py) is the only caller that adds this syntax. Direct `Session.execute` clients keep using the original commands. The worker compares the actual dispatch path with a second full canonical execution, including generated token IDs, step traces and displacement hashes on the same unchanged numerical image. Both start with new Qwen computation. Historical v0.1 and B_gate controls may share an identical prefix. The unassisted comparison uses no memory.

## Read-only preservation lab

```text
Fixed synthetic commands ──► isolated temporary streams ──► ordinary read or fallback
                                            │                        │
                                      displacement             current logits
                                            ↓                        ↓
                         forced unrelated residual + donor     captured outputs
                                            └───────────┬────────────┘
                                               immutable receipts
                                                        ↓
                                       offline NumPy replay and report
```

The application never imports the [evaluation harness](../tools/smoke03.py). The [lab](../tools/lab03.py) reads only synthetic files, with no access to a live session, model object, network or user bank. Model runs are separate, explicit local commands. The harness uses disposable test streams and observes the same console dispatch path. Only the harness adds a donor to an unrelated residual. The resulting distribution is scored offline and cannot change the session. No score, target or diagnostic decision feeds back into generation.

The [v0.4 protocol](PROTOCOL04.md) adds an independent precision check, a complete canonical-control forward, two ordinary-chat steps per stream and a replay of the original six recipient residuals and first-position displacements through the frozen head. Saved synthetic outputs are test receipts only. These files never become an application store or inference input. The [recount](../tools/replay04.py) needs NumPy and no model.

The [v0.3 protocol](SMOKE03.md) keeps the original nonzero first-position test separate from later-position stress and from the plain-text fallback. The diagnostic fails visibly on a missing, switched or inactive donor, a corrupt vector, a changed target or inconsistent metrics. The registered checker stops at the first excessive quadrature error. The separate [post-run review](../tools/review03.py) verifies that rejection and reports the remaining rows. The v0.3 release and scientific decisions remain HOLD.

## Interface

- A field is a single alphabetic name encoded as one token with leading space. Values take one through four tokens, including punctuation. Marker tokens are reserved. Values cannot be silently truncated. Inputs are case sensitive, printable ASCII, at most 512 characters and 64 BPE tokens per encoded segment.
- The GGUF byte vocabulary and merges stay local. The tokenizer handles the supported subset. There is no chat template, special-token registration or language-wide tokenizer equivalence claim. Query layout uses the five-token marked structure from IWT, not a natural-language understanding module.
- Plain text and `/complete` bypass the state engine and run ordinary greedy continuation. They have an independent 1–16 token output budget. This conservative route does not answer implicit memory questions. Malformed slash commands reject. Missing explicit keys abstain.
- `/teach` refuses an existing binding. `/replace` requires an existing or quarantined binding. Authorized writes rebuild a compact active set. On bank rejection the inherited logic can quarantine a binding to suppress stale data. Syntax errors caught before authorization do not mutate anything. The console never evicts a fact automatically.
- Each query builds the current prefix from the question and its actual generated tokens. No previous turn enters Qwen. `/reset` reopens and validates the stream. Attention, Gated DeltaNet and convolution frames are local to a single forward. The independent reset trace checks layer inputs and all final logits after two different histories. Reopening a stream within a process and a cold application restart have different costs.

## Persistence

| Numerical payload | Bytes |
|---|---:|
| 61 × (62 + 2,049) fp32 values | 515,084 |
| 61 signed 64-bit fingerprints, 61 ordinal bytes, count and padding | 552 |
| Seed, magic, quarantine bitmap and checksum | 48 |
| **Active serialized stream** | **515,684** |
| Schema, size, copy count, profile binding and disk checksum | 81 |
| Current-only file | 515,765 |
| Optional single undo payload | 515,684 |
| **Maximum stable file with undo** | **1,031,449** |

A cursor ranges over four positions, logically one byte, transiently a Python loop index. Python objects, activation memory, static model weights, temporary reads and filesystem allocation are outside serialized payload counts. The v3.3 active-stream bound holds for the numerical state. Storage with undo exceeds that bound. A same-directory staging file can temporarily add another 1,031,449 bytes during atomic replacement. The cooperative lock file has zero payload. Per-stream accounting does not limit the number of streams a user creates. The static fp32 Cholesky factor uses 16,777,216 bytes and the shared fp32 head uses 2,034,237,440 bytes.

The app persists a hash of the stream ID and model profile in the envelope. A file lock and byte comparison protect cooperating writers from concurrent stale saves. This is a content check, without a monotonic version counter. Each command obtains a snapshot. A concurrent edit after a query starts can leave that in-flight answer based on the older snapshot. Use one owner per stream.

`/rollback` restores and consumes one snapshot. Successful `/forget` discards the snapshot as well, so rollback cannot reintroduce the deleted binding. Logical deletion cannot erase external copies or filesystem history. Rejected changes that left the file alone do not consume undo. Interrupted writes leave either the previous or new committed file. A leftover staging file is discarded at the next operation. No general guarantee of recovery after disk or power failure is implied.

**Use a trusted local directory.** Checksums detect accidental corruption and profile mix-ups. They provide no authentication or encryption. Numerical vectors can expose the values they represent. Do not teach personal information, credentials or sensitive material. Keep state files and any backups outside source control.

## Boundaries of the evidence

[Mathematics](MATHEMATICS.md) covers the equations, [provenance](PROVENANCE.md) identifies all imported components and [v0.5 protocol](PROTOCOL05.md) fixes the current comparison. Only the offline diagnostics consume targets, hold current-query forward outputs for paired controls, or deliberately transplant donor vectors. The application has no diagnostic checkpoint dependency.
