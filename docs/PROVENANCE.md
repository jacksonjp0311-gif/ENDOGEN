# Component provenance

## v0.11.0 continuity

The [v0.10 release](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/2da308413fc3279f9e727a2757df69de6e3bcc83) supplies the bank, checked lifecycle, addressing, reader, structural stop, tokenizer, model adapter and reference translator. The only changes to the shared transaction modules concern rollback validation. No reference read invokes rollback. The three latest-value controls run the original intent translator, command dispatcher, checked session and reader with their own generated prefixes. Historical translations of tentative edits are inspected offline only.

[216597d](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/216597db42c5f3f44ae68a7fd5d5e00fc99322a0) froze the [native protocol](PROTOCOL11.md), [parser criteria](PARSER11.md), [authored histories](../tools/histories11.py), [native schedule](../tools/panel11.py) and application before scoring. Separate authorship of parser expectations used the public grammar. A duplicated historical prose prefix was excluded by the pre-freeze text comparison. Token IDs for the answer key came from the local tokenizer header. No target key is passed into live generation. No new weights, official datasets or external inference services were used.

The [Bug2Eval adapter](BUG2EVAL11.md) captures specific historical failures with a fixed verifier. For the older isolation and serialization mutation controls, replay now reconstructs the original persistence source and checks its pinned digest. The initial regression run exposed that the old fixture read the changing working copy. Prior archives and test expectations are unchanged.

### Changes after the v0.11 source freeze

Code review found that the new preview rejected an unmarked one-word completion with scope off. None of the registered turns used this input form. The [separate fixture](../evidence/preview11/receipt.json) preserves the failing freeze and the one-line correction. The console also had a misencoded token-range string in command help. The [history check](../tools/replay11.py) permits exactly those two source differences and version metadata. All scored parser predictions must replay byte for byte. No runtime decision changed for any registered case. No Qwen run was repeated.

## v0.10.0 continuity

[6b5b276](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/6b5b276b3ce0f69178b6957e540f62fc0633d3aa) supplies the unchanged numerical engine, persistence, reader, chat template, command dispatcher and reference translator. [75713f5](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/75713f51dae07b657be1f45422e6308a80e14885) froze the [protocol](PROTOCOL10.md), [case schedule](../tools/panel10.py), [worker](../tools/smoke10.py), [guarded session](../endogen/lifecycle10.py), [intent rules](../endogen/intent10.py), [paired audit](../tools/paired10.py) and [historical regressions](BUG2EVAL10.md). The [offline replay](../tools/replay10.py) uses independent expected keys from the GGUF header, inherited reset and numerical validators and recorded full logits. The v0.9 native comparator uses its frozen translator, original dispatcher, session and reader. Presentation is scored separately.

[Chang and Chen](https://arxiv.org/abs/2609.03467) motivate comparing a direct question with an ordinary-language task requiring the same fact and assessing the delivered response separately from retrieval. [Wu et al.](https://arxiv.org/abs/2410.10813) motivate checking updates, retention across sessions and abstention. All three histories are new hand-authored fixtures. No official datasets, scores, learned parameters or benchmark evaluation code are included. No claim of long-history reasoning follows from these short interactions.

## v0.9.0 continuity

[Parent eebf452](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/eebf45229a1bc2a6fb429007d1b1d90556cd330a) supplies the unchanged `scope08` translation reference, CLI, model, bank, reader, stopping, persistence and diagnostic code. The runtime additions are [context09](../endogen/context09.py) and the [console integration](../endogen/console.py). [9c4634a](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/9c4634a63979c381c73808a7d56c6bf9869d6c30) fixed the [registration](PROTOCOL09.md), [inputs](../tools/panel09.py), [worker](../tools/smoke09.py), and [three reproduced v0.8 defects](BUG2EVAL09.md). No historical branch, trained component or dataset is imported into this release.

[Research translation](RELEVANCE09.md) links LOCOMO-CONV and LongMemEval. Their evaluations motivated independently written scenarios. No benchmark content, score or implementation is reused. The v0.9 [replay](../tools/replay09.py) reuses the pinned v0.6 resource and reset checks, v0.7 partition and fixed-donor routines, and v0.8 ordinary-forward verification. All comparison targets are offline. Both fresh model processes used the same local assets identified below.

## v0.8.0 continuity

The [parent](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/a341783c9cd7861392b99d2a415a4d1c4279d2c7) provides the complete unchanged bank, admission and state format, reader, reset, head, stopping, chat template, command dispatcher and diagnostic bounds. The new [entry point](../endogen/console.py) and [input grammar](../endogen/scope08.py) wrap those paths. Commit [5719674](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/57196747d8792899746b2f628a3bfd7574063efc) froze the [protocol](PROTOCOL08.md), [synthetic panel](../tools/panel08.py), [worker](../tools/smoke08.py) and [mutation fixtures](BUG2EVAL08.md). All examples are hand-authored and fictitious. None are taken from private conversations.

The worker reuses the v0.6 supervisor and v0.7 independent chat renderer. The [recount](../tools/replay08.py) uses fixed expected token IDs from the GGUF metadata, the v0.7 full-distribution and original forced checks, v0.6 resource and reset checks, and the existing operation and ordinal validators. Its history check compares every earlier manifest with the corresponding Git tree, retained evidence with disk and inherited v0.7 source with the checkout. Only the Python launcher and version identifier differ within previously existing runtime files. Install metadata points to the new wrapper. Run older manifests from their own releases.

## v0.7.0 continuity

The [v0.6 reference](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/3a40e61c663a7c4a624aa5cd594e4969bda869d5) supplies the unchanged engine, state, generation, access, chat and supervisor paths. The runtime edits are confined to [console dispatch](../endogen/cli.py) and [marked request translation](../endogen/requests07.py). Commit 6a166ea5da6c0dc168863ee58281a7560a0abf2e froze the [protocol](PROTOCOL07.md), cases, [worker](../tools/smoke07.py), [range audit](../tools/bounds07.py) and [three historical bug reproductions](BUG2EVAL07.md). The worker extends the v0.6 harness with observation of live prefixes and independent template rendering. The [recount](../tools/replay07.py) imports prior reset, resource, ordinal and operation checks. All new prompts are hand-written benign synthetic fixtures.

### Research context

- Qing, Shi and Vosoughi distinguish factual access from using evidence across a conversation in [UTILMEM](https://arxiv.org/abs/2608.30508). This motivates separate retrieval, expression and non-use observations. No benchmark data were imported and no multi-session synthesis is claimed.
- O’Neill and colleagues study repeated parameter updates and varied factual restatements in [Can a Language Model Learn Facts Continually in Its Weights?](https://arxiv.org/abs/2607.11020). Here the changes are numerical records and explicit paraphrase templates. Backbone weights remain frozen.
- Jeong, Kim and Kang study distribution preservation during editing in [KLOD](https://arxiv.org/abs/2608.27839). This audit measures full-vocabulary drift at matched prefixes without any optimizer or target exclusions. The range proof is self-contained.

## v0.6.0 continuity

The parent is the unmodified local [v0.5 HOLD](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/744fede62fe9ff63611f3fcd588eb62da4273bf3), a descendant of published v0.4.0. The [budget](RECOVERY06.md), [panel](../tools/panel06.py), [protocol](PROTOCOL06.md), [supervisor](../tools/monitor06.py), [worker](../tools/smoke06.py), application and [offline mutations](BUG2EVAL06.md) were committed at 21a891a2be45c8c6a877437de90d095f466eb8ba. Scoring and release checks are separate from inference. The implemented bank, role fields, reader, structural stop, stream format, engine and v0.5 stage diagnostics remain byte-identical to the parent.

The template source is the local GGUF metadata field `tokenizer.chat_template`, SHA-256 `e84f32a23fdda27689f868aa4a1a5621f41133e51a48d7f3efcbea2839574259` over UTF-8. The live adapter uses a fixed rendering of its single-user branch. The [independent metadata test](../tests/test_chat06.py) uses the trusted GGUF header and a sandboxed Jinja renderer with special-token-aware BPE. It reads no tensor data. The model and native library hashes remain the ones below. No extra adapter checkpoint is used by v0.6.

## v0.5.0 continuity

The baseline is [published v0.4.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf). The [protocol](PROTOCOL05.md), [target table](../tools/panel05.py), [worker](../tools/smoke05.py), application and [regression pairs](BUG2EVAL05.md) were fixed at `a4b8c407634d9268d6845771858682faef50ce94`. The v0.5 questions and fixtures are hand-authored synthetic inputs. The [recount](../tools/replay05.py) runs independently of the worker using saved outputs, NumPy and the frozen precision policy.

The comparison imports the original package under a separate namespace from a trusted local v0.4 checkout. Its manifest SHA-256 is `1a11b709045112192852be9b974d1c8fdd30be09ee57431ed89216911f8e70c4`. The second execution uses the canonical query and the same serialized image, frozen backbone, tokenizer and covariance factor. This compares expression on identical state. It does not independently recreate the writes or constitute a second independent sample. Historical manifests remain bound to their own source trees.

The [interruption verifier](../tools/hold05.py) and [timeout mutation](TIMEOUT05.md) were added after the supervised run. They preserve the recorded error and exclude it from completed comparisons. The [partial summary](../evidence/v0.5.0/partial.json) cannot pass the original full-panel gate. The raw archive retains all 50 records and 18 unique vector files. The package version is 0.5.0.dev0 pending human review.

## v0.4.0 continuity

The starting point is published [v0.2.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/6df8dbea995d83bb3fe3712811dc75082a767eea) and the retained v0.3 HOLD at `50765afd34b6f480680a424577b07b8e67a96fc3`. The [protocol](PROTOCOL04.md), independently transcribed [target IDs](../tools/panel04.py), integration policy and console were fixed at `f36492597c97693b6d7a9f59b9e23de4e9f1a155`. A [pre-load correction](PRELOAD04.md) at `a8c1d1ea5627415a0f42dbddd65c77331f460e1b` fixed one comparator-hash name and debited seven seconds before any model load.

| Component | Origin and boundary |
|---|---|
| [Console translator](../endogen/ask.py) | New deterministic read forms. The [CLI](../endogen/cli.py) dispatches to the v0.2 engine. No reader, state, permissions or weight change. |
| [Worker](../tools/smoke04.py) | Inherits the v0.3 process limits, vector encoding and v0.2 comparator code. Uses the same local assets and seed. The two new streams and targets are synthetic. Tokenizer preflight used only GGUF metadata. |
| [Precision policy](../tools/precision04.py) | Independent NumPy direct and partition calculations and centered-variance integration. Uses prior logits only for historical checks. No new training or scoring rule in the runtime. |
| [Independent replay](../tools/replay04.py) | Checks pinned commits, all three earlier manifests, unchanged evidence, donor/source correspondence, command order and matched outcomes. Older manifests bind source to the corresponding old revision. |
| [Bug2Eval controls](BUG2EVAL04.md) | Two intentional parser faults tested with the same pinned MIT tool. The earlier seven captures and their hashes are retained. |

## v0.3.0 preservation lab

[Release v0.2.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/6df8dbea995d83bb3fe3712811dc75082a767eea) is the rollback point. The [pre-run commit](https://github.com/jacksonjp0311-gif/ENDOGEN/commit/4685633ea50244e495684a01a1aeef7e6874dd70) freezes the protocol, instruments and regression controls. All prior inference modules and numerical formats are unchanged. Only the new offline diagnostic module was added under `endogen/`. The installed application still identifies as v0.2.0 because the candidate failed a functional gate.

| Component | Derivation and limits |
|---|---|
| [New lab](../tools/lab03.py) and [receipt checks](../endogen/preservation.py) | Independent NumPy log-softmax and scalar checks. Reuses the v0.2 frozen fixture definitions and command recount. There is no retrospective reconstruction of missing vectors. |
| [Single-run worker](../tools/smoke03.py) | Derived from [smoke02](../tools/smoke02.py). Reuses its panel, control forwards, diagnostic procedure, command parser, and original process monitor. Adds lossless synthetic outputs and the second-position comparison. No training or change to Qwen. |
| [Post-run review](../tools/review03.py) | Independent follow-up on saved outputs after the registered quadrature failure. Recomputes the failed integral at 32, 64 and 128 nodes for diagnosis only. |
| [Evidence replay](../tools/replay03.py) | Checks earlier manifests against their own Git commits, historical evidence, frozen code, submitted vector inventory and v0.3 metrics. |
| [Two new Bug2Eval controls](BUG2EVAL03.md) | Reuse the [pinned upstream and adapter](BUG2EVAL.md). Both are injected defects in disposable copies. Prior captures remain unchanged. |

The research papers in [Mathematics](MATHEMATICS.md) inform the measurement design. No external model, paper implementation, edited weight or dataset was imported. All stored vectors are generated by the fixed synthetic smoke. They include synthetic residuals and read displacements and must be treated as potentially decodable. Do not adapt the publication workflow to private sessions.

## v0.2.0 change record

[ENDOGEN v0.1.0](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/dc584baadf7867c7fe23969d795214a2300a5b13) is the immediate parent and rollback point. The [protocol commit](https://github.com/jacksonjp0311-gif/ENDOGEN/tree/9eba14b9580c21e9e4e6c5c20499ea59a5c8f255) freezes the new read-strength decision, console wiring, reduced fixture and matched Qwen harness. The historical comparator keeps the original minimum. The numerical state, persistence format, access rules, stop signal, loader and model assets carry over. The new [recount](../tools/replay02.py) checks both the historical Git objects and the frozen candidate. The optional [Bug2Eval integration](BUG2EVAL.md) documents its upstream pin, API, MIT terms and provenance of each snapshot. No regression tool code enters the reader.

## v0.1.0 import inventory

ENDOGEN v0.1.0 descends from the [IWT v3.3 review snapshot](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526). The import used a clean checkout at that exact commit. The original MIT copyright and [license](../LICENSE) are retained. No IWT history, branch or weights were moved. The first ENDOGEN commit `8a56f7b4350e682231158726379d20038d7c9fa1` is the rollback point for the implementation and smoke protocol.

## Code inventory

Links in this table resolve to the exact IWT snapshot used for the port. See the [version-by-version evidence](LINEAGE.md) and the [v1.3 evidence notes](INFORMATION.md) for the original milestones.

| ENDOGEN file | IWT source and transformation |
|---|---|
| [bank.py](../endogen/bank.py) | [v2.6 bank26.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/mutable-v2-6/bank26.py), complete active-set implementation with LF endings. FIFO experiment remains unused. |
| [address.py](../endogen/address.py) | [v2.5 address25.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/ordered-v2-5/address25.py), projection generator and address operation without obsolete accumulated-state packing, plus [v2.4 geometry24.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v2-4/geometry24.py) row validation and normalization. |
| [state.py](../endogen/state.py) | [v3.0 interface30.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/qualification-v3-0/interface30.py), parser, quarantine and state framing with package imports. |
| [markers.json](../endogen/markers.json) and [relevance.py](../endogen/relevance.py) | Fixed grammar metadata only from [v3.3 panel A](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/panels/A.json). Explicit commands render layout 0 per [v2.6 panels26.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/mutable-v2-6/panels26.py). No cue records, questions, predictions or training data are included in the package. |
| [reader.py](../endogen/reader.py) | [v3.2 metric](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/influence-v3-2/influence32.py), [structural stopping](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/influence-v3-2/termination32.py) and [v3.3 matched raw arm](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/alignment33.py). Removed fitted and shuffled modes. Preserved materialization before fp32 normalization to reproduce the original reduction order. |
| [backbone.py](../endogen/backbone.py) and [adapter tests](../tests/test_backbone.py) | Adapted [runtime20.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/associative-v2/runtime20.py) and its [tests](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/associative-v2/test_runtime20.py). Retained layer arithmetic, independent frame traces and full head. Load the frozen base directly without the old surgery harness, learned splices or controller. |
| [gguf_weights.py](../endogen/gguf_weights.py) and [qwen_gguf.py](../endogen/qwen_gguf.py) | Project-local IWT loader sources identified by the public [runtime receipt](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v3-3/results/seal/runtime_resource.json). Verified local bytes against the two hashes below before copying. Normalized line endings and made the weights import relative. The original source files were local to the project and absent from the public tree. |
| [smoke.py](../tools/smoke.py) | New bounded harness with B_gate blend from [reader24.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v2-4/reader24.py), radius 4 from [reader22.py](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/expression-v2-2/reader22.py). Frozen comparison checkpoint verified against the [v2.4 freeze](https://github.com/jacksonjp0311-gif/interior-web-transformer/blob/76a3f7ada1cb43a47e0bb6ac83530835dbece526/research/alignment-v2-4/results/freeze.json). |
| Remaining source, tests and receipts | New command service, local BPE wrapper, atomic disk envelope, distortion diagnostics, numerical oracles and audits. Recount scripts identify their source files and pinned hashes. Only synthetic examples are used. |

## Source SHA-256

| Input | Hash |
|---|---|
| Original gguf_weights.py | `2b2738bbf87f8fb646bea0cde1f764b086f4cc9e6000f3ace91710d78387239f` |
| Original qwen_gguf.py | `1b0abdfb2ea6dac48cdc2e029bf51fef648da41d7c3e0e62b1b0670c8832fc59` |
| Qwen3.6-35B-A3B Q4_K_M | `671e47e0ec53c665d048b98c3ecbfd5236b5ca9c3e02ed19fc8f81f7b85140c7` |
| GGML base library | `645538131f61107314a1fb38ee43b392ce76a16d1a6811f065b693c9552d8e18` |
| B_gate seed 201 comparison only | `efc1599c0ad6e023547aebbfc2d8653c8a80d46ca90f20777fbfd047a543ef8c` |
| Derived Cholesky factor | `62c247b131d931bd202e424db7b72c8615b2bc8ca87f7e7efbff0435dec57ef3` |

The model, native library and historical checkpoints remain local. The raw application needs only the first two runtime assets. Synthetic [source parity](../tools/source_parity.py) checks the port against the historical implementation, including failed transactions and inactive reads. It does not reproduce full historical Qwen inference.
