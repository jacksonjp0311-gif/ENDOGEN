# Component provenance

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
