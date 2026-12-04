# Reproduction and review

Run these commands from the ENDOGEN repository root. The pinned evidence and [source inventory](PROVENANCE.md) are public. Only the last section needs local model assets.

## 1. Verify the small public archive

```sh
python -B tools/replay.py
```

The [independent recount](../tools/replay.py) checks the frozen example tokens, stream/command sequence, lengths, assignment of forced donors, actual displacement norms and scalar loss identity, then rebuilds the paired summary. The [manifest](../evidence/sha256.json) covers published source, documentation, fixtures and evidence except itself. Reset traces, omitted logits, numerical vectors and timings cannot be independently reconstructed from a compact record. This is evidence replay, separate from a full new inference run.

## 2. Run the software tests

Use the tested [environment](../README.md#run-locally) and install psutil for the supervisor fixture. For fully offline installation have the compatible local wheels, setuptools and wheel available. No online dependency installation happens at runtime.

```powershell
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation ".[smoke]"
$env:OMP_NUM_THREADS = "2"
$env:MKL_NUM_THREADS = "2"
python -B -m unittest discover -s tests -v
```

If psutil and PyTorch live in separate interpreters, run the command above with PyTorch and run `python -B -m unittest discover -s tests -p test_supervisor.py -v` separately with psutil. A skipped monitor fixture alone is insufficient. Tests use synthetic tensors and temporary files. The numerical checks compare the deployed dual to an independent primal recomputation and verify an explicit counterexample for signed stopping.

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

## 4. Optional historical smoke on a compatible workstation

Only run as a separately authorized local reproduction on an idle machine. Keep the release archive untouched. The test supervisor needs psutil and a PyTorch worker interpreter. Set the five variables below to the verified local assets, worker executable and a **new output directory** outside the checkout. The extra B_gate checkpoint is read only by the comparison harness. No token chooser or historical checkpoint enters the application reader. All inputs are visible in the [frozen script](https://github.com/jacksonjp0311-gif/ENDOGEN/blob/8a56f7b4350e682231158726379d20038d7c9fa1/tools/smoke.py).

```powershell
python -B tools/smoke.py --python $WorkerPython --model $QwenGGUF --ggml-lib $GgmlLibrary --gate $HistoricalBGate201 --out $NewOutput
if ($LASTEXITCODE) { throw "Inspect partial receipts and stop" }
python -B tools/replay.py --source $NewOutput --print-json
```

The worker makes genuine fresh forwards for both reset-probe histories. It reuses only identical question prefixes in the comparator, and identical unassisted question outputs within a group. This reuse changes timing, so compare user-path latency separately. The application has no shared question cache.

The corrected supervisor accounts for the process tree. The published smoke summary intentionally leaves peak RSS unverified. For a new execution inspect its own resource receipt independently. We retain all original observations. Software checks do not qualify behavior on other identities, loads, backbones or normal conversations.

## Rollback

The implementation and protocol are frozen at `8a56f7b4350e682231158726379d20038d7c9fa1`. A separate checkout of that revision recovers the original implementation before the supervisor correction. The application's `/rollback` is a different operation. It restores one local numerical snapshot and consumes it. Neither operation changes IWT.
