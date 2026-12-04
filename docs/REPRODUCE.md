# Reproduction and review · v0.11.0

## 1. Recount the archived study offline

Start with a full Git checkout, Python 3.11+ and NumPy. No Qwen, GGML, chat renderer, network, model state or training code is needed for replay.

```sh
python -B tools/parser11.py
python -B tools/replay11.py --history
# Optional standalone v0.9 and original fixed-pair audit
python -B tools/paired10.py
python -B tools/bounds07.py
python -B tools/review03.py
python -B tools/precision04.py --archive
```

The [v0.11 audit](../tools/replay11.py) checks the [raw trace](../evidence/v0.11.0/trace.jsonl), [resource checkpoints](../evidence/v0.11.0/resource.json), [summary](../evidence/v0.11.0/summary.json) and [file manifest](../evidence/v0.11.0/sha256.json). The history flag additionally checks the source freeze and earlier manifests against Git objects. Omit it for a plain archive. To reproduce the interrupted v0.5 rejection independently, run `python -B tools/hold05.py --history` in a separate checkout of 744fede. For the v0.6 reference, run `python -B tools/replay06.py --history` in a separate checkout of 3a40e61. The v0.7 replay belongs to checkout a341783. For v0.8 use checkout eebf452. For v0.9 use checkout 6b5b276. For v0.10 use checkout 2da3084. Run historical programs against their own source pins. The v0.3 rejection is preserved.

The [parser replay](../tools/parser11.py) checks regenerated cases against frozen bytes, applies the actual routing code with separate symbolic stores and reproduces every prediction and the complete summary. Its standard-library path runs without a model. Do not use the authoring or capture switches for replay. The native audit independently reconstructs targets, compares recorded winners, checks the two process identities and verifies stream continuity. The descriptive chat judgments are recorded separately and bound to the prompts and responses. Replaying the judgment counts cannot independently establish their subjective quality.

Compressed evidence contains synthetic fp32 logits (248,320 entries) or 2,048-element recipient residuals and displacement vectors. Filenames hash the decompressed little-endian bytes. The manifest hashes the stored files and excludes itself. Offline recount checks arithmetic and recorded transitions. It does not regenerate missing activations or independently resample time, memory or power.

## 2. Run the software tests

Use the tested [environment](../README.md#run-locally) and install psutil for the supervisor fixture. For fully offline installation have the compatible local wheels, setuptools and wheel available. No online dependency installation happens at runtime.

```powershell
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation ".[smoke]"
$env:OMP_NUM_THREADS = "2"
$env:MKL_NUM_THREADS = "2"
python -B -m unittest discover -s tests -v
```

If psutil and PyTorch live in separate interpreters, run the command above with PyTorch and run `python -B -m unittest discover -s tests -p test_supervisor.py -v` separately with psutil. Also run `python -B -m unittest discover -s tests -p test_monitor06.py` with psutil. Every skipped fixture must be covered in one environment. Tests use synthetic tensors and temporary files. The numerical checks compare the deployed dual to an independent primal recomputation and verify an explicit counterexample for signed stopping.

The optional [original Bug2Eval guide](BUG2EVAL.md) and [two new preservation controls](BUG2EVAL03.md) give the pinned source and offline commands for all seven before/after pairs. The [two question controls](BUG2EVAL04.md) bring the total to nine. The [five v0.5 pairs](BUG2EVAL05.md) bring it to 14, including two reduced historical failures and three controlled mutations. Regular tests validate the contracts without executing Bug2Eval. The additional [timeout scoring control](TIMEOUT05.md) was added after the run and brings the review total to 15. Three [v0.6 recovery and chat mutations](BUG2EVAL06.md) bring the total to 18. Three [historical parser failures](BUG2EVAL07.md) bring the total to 21. Four [v0.8 controlled routing mutations](BUG2EVAL08.md) bring the total to 25. Three [historical v0.8 routing defects](BUG2EVAL09.md) bring the total to 28. Three [v0.9 intent failures](BUG2EVAL10.md) bring the total to 31. [Four v0.10 defects](BUG2EVAL11.md) bring the total to 35. A [preview-only developer fixture](../tools/bug2eval_preview11.py) brings it to 36. Use the pinned checkout for all pairs.

```sh
python -B tools/bug2eval_cases.py ../bug2eval
python -B tools/bug2eval03.py ../bug2eval
python -B tools/bug2eval04.py ../bug2eval
python -B tools/bug2eval05.py ../bug2eval
python -B tools/timeout05.py ../bug2eval
python -B tools/bug2eval06.py ../bug2eval
python -B tools/bug2eval07.py ../bug2eval
python -B tools/bug2eval08.py ../bug2eval
python -B tools/bug2eval09.py ../bug2eval
python -B tools/bug2eval10.py ../bug2eval
python -B tools/bug2eval11.py ../bug2eval
python -B tools/bug2eval_preview11.py ../bug2eval
```

## 3. Reconstruct historical references

Use an independent clean checkout. The parity script imports code from the specified IWT tree, so use only a trusted source.

```sh
git clone --single-branch --branch research/alignment-v3-3 https://github.com/jacksonjp0311-gif/interior-web-transformer.git ../iwt-archive
git -C ../iwt-archive switch --detach 76a3f7ada1cb43a47e0bb6ac83530835dbece526
python -B tools/information.py ../iwt-archive
python -B tools/recount_iwt.py ../iwt-archive
python -B tools/source_parity.py ../iwt-archive
```

The first two scripts need only the standard library. The third uses CPU PyTorch and NumPy. [Information audit](INFORMATION.md) describes the rare first-write labels and context pairing. [Lineage](LINEAGE.md) traces the later bank, geometry and stopping decisions.

## 4. Optional template verification and campaign boundaries

With the pinned trusted GGUF, the worker dependencies and Jinja2 (tested with 3.1.6), compare nine independent metadata renderings without loading weights.

```powershell
python -B tests/test_chat06.py --gguf $QwenGGUF
```

Only the [original worker](../tools/smoke11.py) at the frozen commit was used for scoring. Its invocation is recorded below for provenance. The authorized allowance was consumed. Do not rerun these scored inputs. The release checkout rejects them and refuses existing output directories. If a future independent reproduction is authorized, freeze a fresh panel, new scoring targets and resource limits first. A partial run cannot be resumed from cumulative statistics.

```powershell
# Historical command at 216597d only
python -B tools/smoke11.py --python $WorkerPython --model $QwenGGUF --ggml-lib $GgmlLibrary --out $NewOutput
```

A supervisor using psutil watches a coordinator and two sequential Qwen processes. The second starts after the first has fully exited. The native v0.10 reference reuses that process, with independent generated prefixes and the same numerical state. Offline replay recomputes statistics from vector receipts. It cannot itself prove what a different checkpoint would generate. Both loads count toward the same clock. The temporary numerical state is discarded after the study. The raw trace includes the process boundary, incoming file checksums, per-turn active and envelope digests and paired outputs. Recount verifies those receipts without reconstructing a model process. The worker needs local CPU PyTorch, NumPy, tokenizers and Jinja2 for the independent control. The live console has no Jinja2 dependency. It never fetches a checkpoint. No B_gate file is required. The [recovery record](RECOVERY06.md) and [registered criteria](PROTOCOL11.md) specify the budget and controls.

## Rollback and limits

Check out tag `v0.10.0` in another directory to restore the prior prototype. No state migration is required. Keep evidence and test streams separate from the original checkout. The live console's `/rollback` restores one local numerical snapshot and consumes it. This operation never changes model weights or IWT. The supervised test uses synthetic temporary streams and leaves the previous releases intact.
