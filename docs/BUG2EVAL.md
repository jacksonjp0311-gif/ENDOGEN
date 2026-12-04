# Offline functional regressions

ENDOGEN v0.2.0 uses [Bug2Eval 0.1.3](https://github.com/jacksonjp0311-gif/bug2eval/tree/8b794dec92a41a3c974f378517b229cbe6c816d1) as an **optional local test dependency**. Its [MIT license](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/LICENSE) credits James Jackson. Its [package declaration](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/pyproject.toml) lists Python 3.10+ and zero required dependencies. ENDOGEN's numerical fixtures still require CPU PyTorch. The console imports no Bug2Eval code. No Bug2Eval package source, weights or private state images are bundled.

## What the five checks establish

Each case contains a tiny source module, an empty package marker and the same protected `verify.py` on both sides. All five reproduced their specific assertion with exit 1 before and passed with exit 0 after. No timeout or verifier modification was accepted. The [validation receipt](../evidence/bug2eval/receipt.json) records the module, verifier and archive hashes. The per-case metadata also records the prompt hash and sizes.

| Snapshot pair | Failing behavior | Evidence boundary |
|---|---|---|
| [Punctuation](../evidence/bug2eval/punctuation/metadata.json) | The v0.1.0 reader's shared radius lets the space logit win in the reduced head. | The real [v0.1.0 reader](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/dc584baadf7867c7fe23969d795214a2300a5b13/endogen/reader.py) is paired with the v0.2.0 source. The same newly supplied [numerical verifier](../tools/punctuation_case.py) is overlaid on both. This four-logit fixture demonstrates a mechanism. Only the separate native smoke tests actual Qwen. |
| [Serialization](../evidence/bug2eval/serialization/metadata.json) | Reopening a stream reads the earlier snapshot after a second save. | Injected control. The healthy implementation loads the current bytes. |
| [Revision](../evidence/bug2eval/revision/metadata.json) | An existing binding reports success without committing its new value or removing its tail. | Injected control. The healthy implementation replaces both value and length. |
| [Stream isolation](../evidence/bug2eval/isolation/metadata.json) | Distinct synthetic stream names map to one filename under the same profile. | Injected control. The healthy implementation keeps distinct files and values. |
| [Termination](../evidence/bug2eval/termination/metadata.json) | A deliberately wrong signed end signal causes premature stopping and overrun. | Injected control. The healthy implementation checks next-ordinal membership. |

The last four are deliberate single-site changes in disposable copies. They show that the tests detect those faults. They were never observed v0.1.0 bugs. No solver, autonomous repair, external command selected by a model or model inference participates. None of the five outcomes establishes a scientific recall or preservation result.

## Verify from a clean checkout

Use a trusted clean local copy of commit `8b794dec92a41a3c974f378517b229cbe6c816d1`. Run from ENDOGEN with the Python environment used for CPU tests. The adapter imports that copy's `src` directly. It requires no network, package installation, model files or GitHub access.

```sh
python -B -m unittest discover -s tests -p test_bug2eval_cases.py
python -B tools/bug2eval_cases.py ../bug2eval
```

The first command audits the published contracts and hashes using only the standard library. The second executes [Bug2Eval validation](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/src/bug2eval/runner.py) in disposable workspaces. Use only trusted source checkouts. Verifier integrity checks do not isolate programs at the OS level. The command array is always `["python", "-B", "verify.py"]`, with a 60-second timeout per side. The adapter makes the calling interpreter's package directories available to child Python on Windows. None of its local paths enter the receipt.

For optional recapture, use a full ENDOGEN clone containing the original release commit. Specify a new output directory outside the working tree.

```sh
python -B tools/bug2eval_cases.py ../bug2eval --capture ../endogen-cases-local
```

The [adapter](../tools/bug2eval_cases.py) uses [capture_directories](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/src/bug2eval/capture.py) and the schema 1.0 [load_case](https://github.com/jacksonjp0311-gif/bug2eval/blob/8b794dec92a41a3c974f378517b229cbe6c816d1/src/bug2eval/models.py) API. After capture it replaces absolute directory names with logical names, removes generic workflow boilerplate, normalizes tar owner and time fields, asserts unchanged member bytes, and updates the artifact hashes before validation. Capture dates and compressed bytes can vary with time or compression libraries. Compare module and verifier hashes across recaptures. Replaying the supplied archive compares its exact compressed digests as well.
