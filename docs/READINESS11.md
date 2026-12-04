# Release decision guide

**v1.0 decision — NO-GO.** The supported use is supervised, local research with synthetic facts on the pinned installation. A successful software release can demonstrate a reproducible workflow. It cannot establish the safety of a misplaced read. See the [decision ledger](EVIDENCE.md), [registered gates](PROTOCOL11.md) and [mathematical limits](MATHEMATICS.md).

## Before using a research build

- [ ] Match the tag, manifest, frozen GGUF, native library and chat template to the [provenance record](PROVENANCE.md).
- [ ] Follow the [offline installation and replay steps](REPRODUCE.md). Keep the numerical state outside the repository.
- [ ] Use the [grammar preview](GRAMMAR11.md) on synthetic examples. Confirm the intended stream at startup. Keep scope off until needed.
- [ ] Exercise explicit teach, correction, reset, read, rollback, deletion and absence in a disposable stream. Check attribution and any rejection reason before proceeding.
- [ ] Exit, restart with the same arguments, and inspect a different stream for isolation. Follow [recovery instructions](STATE11.md) on a conflict or invalid file.
- [ ] Keep chat parity, native exactness and forced preservation separate. A fallback match tells you nothing about damage from an incorrect activation.

## What remains experimental

| Boundary | Evidence needed before broader use |
|---|---|
| Consent and relevance | Independent, representative users or histories with ambiguous phrasing, hedges, conflicting facts, unsupported inputs and same-topic ordinary questions. Measure false reads and writes separately. A lexical filter cannot certify intent. |
| Persistence and recovery | Real interruption and storage-fault testing on supported filesystems, reviewed migration and recovery, documented access controls and a threat model. Checksums alone provide neither authentication nor confidentiality. Logical deletion cannot guarantee secure erasure. |
| Recall | Independent native histories covering longer sessions, interference, occupancy, repeated changes and more varied tokenization. Report exact values, termination, abstention and answer usefulness separately. |
| Language preservation | Keep genuine fixed donors and the paired **0.25-nat upper endpoint**. Require all existing gates on held-out histories. Validate both ordinary use and unwanted activation with enough independent events to estimate severity. |
| Scope and portability | Reproduce the results independently on the supported stack before broad claims. Any additional backbone, tokenizer, platform or user population needs its own validation. |

These are open questions for human review. This release authorizes no background work, autonomous edits, retraining, deployment or additional scored run.
