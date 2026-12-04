# Reproduction and review · local HOLD

Run these commands from the ENDOGEN repository root. The pinned evidence and [source inventory](PROVENANCE.md) are public. Only the optional native smoke needs local model assets.

## 1. Replay without Qwen

Use Python 3.11+ and NumPy in the full local `research/preservation-v0-3-hold` checkout. The following commands are read-only. The first rechecks archived v0.2 scalar measurements. The second reports the full post-run review, including the failed integration. The third verifies the [local manifest](../evidence/v0.3.0/sha256.json), earlier manifests and the [pre-run freeze](SMOKE03.md).

```sh
python -B tools/lab03.py --archive
python -B tools/review03.py
python -B tools/replay03.py --history
```

The frozen command `python -B tools/lab03.py` is expected to exit nonzero with `KL integral discrepancy`. This is the original functional blocker. The review tool first requires that rejection, then inspects all observations and checks numerical convergence. It exits successfully when the **HOLD is reproduced**. It cannot authorize release.

Add `--json` to either diagnostic call for per-context and second-position records. Omit `--history` on a downloaded source archive. To run the exact original replay programs, use their own tagged checkout because those older manifests include the README, package metadata and other versioned source. The v0.3 replay handles both older releases in this checkout.

Each vector in [the local evidence directory](../evidence/v0.3.0/vectors) is a gzip stream of contiguous little-endian float32 bytes. Its filename stem hashes the uncompressed payload. File hashes in the local manifest cover the compressed bytes. There are 248,320 elements per output vector and 2,048 per displacement or recipient residual. The [trace](../evidence/v0.3.0/trace.jsonl) names them by digest. Identical vectors are stored once. No pickle, model import, local state or network connection is needed for replay. These records support exact output-distribution checks. They do not reproduce the backbone forward or independently measure elapsed time and RSS.

## 2. Run the software tests

Use the tested [environment](../README.md#run-locally) and install psutil for the supervisor fixture. For fully offline installation have the compatible local wheels, setuptools and wheel available. No online dependency installation happens at runtime.

```powershell
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation ".[smoke]"
$env:OMP_NUM_THREADS = "2"
$env:MKL_NUM_THREADS = "2"
python -B -m unittest discover -s tests -v
```

If psutil and PyTorch live in separate interpreters, run the command above with PyTorch and run `python -B -m unittest discover -s tests -p test_supervisor.py -v` separately with psutil. A skipped monitor fixture alone is insufficient. Tests use synthetic tensors and temporary files. The numerical checks compare the deployed dual to an independent primal recomputation and verify an explicit counterexample for signed stopping.

The optional [original Bug2Eval guide](BUG2EVAL.md) and [two new preservation controls](BUG2EVAL03.md) give the pinned source and offline commands for all seven before/after pairs. The regular tests validate their archive contracts without executing Bug2Eval.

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

## 4. Optional v0.3.0 smoke on a compatible workstation

Only run as a separately authorized local reproduction on an idle machine. Keep the release archive untouched. The test supervisor needs psutil and a PyTorch worker interpreter. Set the five variables below to the verified local assets, worker executable and a **new output directory** outside the checkout. The extra B_gate checkpoint is read only by the comparison harness. No token chooser or historical checkpoint enters the application reader. All inputs are visible in the [frozen script](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/4685633ea50244e495684a01a1aeef7e6874dd70/tools/smoke03.py).

```powershell
python -B tools/smoke03.py --python $WorkerPython --model $QwenGGUF --ggml-lib $GgmlLibrary --gate $HistoricalBGate201 --out $NewOutput
if ($LASTEXITCODE) { throw "Inspect partial receipts and stop" }
python -B tools/lab03.py --source $NewOutput --json
# Only to diagnose a repeat of the same integration failure
python -B tools/review03.py --source $NewOutput --json
```

The worker makes genuine fresh forwards for both reset-probe histories. It reuses only identical generated prefixes in the comparator, and identical unassisted question outputs within a group. This reuse changes timing, so compare user-path latency separately. The application has no shared question cache.

The corrected supervisor accounts for the process tree. The v0.1.0 summary intentionally leaves peak RSS unverified. The v0.2.0 supervisor records a sampled sum across the process tree. For a new execution inspect its own resource receipt independently. We retain all original observations. Software checks do not qualify behavior on other identities, loads, backbones or normal conversations.

## Rollback and limits

Check out tag `v0.2.0` in another directory to restore the prior prototype. No state migration is required. Keep evidence and test streams separate from the original checkout. The live console's `/rollback` restores one local numerical snapshot and consumes it. This operation never changes model weights or IWT. The supervised test uses synthetic temporary streams and leaves the previous releases intact.
