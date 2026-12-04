# Reproduction and review · v0.5.0 development HOLD

## 1. Verify all evidence without loading Qwen

Run from a full Git checkout with Python 3.11+ and NumPy. These commands read only repository files and Git objects.

```sh
python -B tools/review03.py
python -B tools/precision04.py --archive
python -B tools/hold05.py --history
```

The first command requires the historical 32-node rejection and explains it. The second checks all 40 archived distribution comparisons under the prospective 64/128 policy. The third independently checks the [new trace](../evidence/v0.5.0/trace.jsonl), [numerical receipt](../evidence/v0.5.0/partial.json), [file hashes](../evidence/v0.5.0/sha256.json), the four earlier manifests against their own commits, and the protocol and worker pins. Omit `--history` for a source archive. Run old manifest-specific programs in their own pinned checkout. To reproduce the original v0.3 rejection directly run `python -B tools/lab03.py` and expect a nonzero status and `KL integral discrepancy`. This is intentional.

Compressed vectors are contiguous little-endian fp32 synthetic values with 248,320 entries for logits or 2,048 for residuals and displacements. Each filename stem is the SHA-256 of the decompressed bytes. The release manifest hashes compressed files, including historical archives, and excludes itself. The trace names each vector by digest. The offline replay can verify distributions, declared operations and differences in captured images. It cannot regenerate unsaved backbone activations or measure past RSS. The native head test uses the six original recipient and donor pairs separately from the two new streams. No runtime query reads this archive.

The [interruption verifier](../tools/hold05.py) explicitly requires the recorded decoder error and missing observations. It fails if the [full verifier](../tools/replay05.py) accepts this run. Running `python -B tools/replay05.py --history` directly must exit nonzero with `Incomplete worker or invalid resource measurements`. Successful archive replay only verifies the HOLD. Eight fresh distribution comparisons are available, and CPU time was never finalized.

## 2. Run the software tests

Use the tested [environment](../README.md#run-locally) and install psutil for the supervisor fixture. For fully offline installation have the compatible local wheels, setuptools and wheel available. No online dependency installation happens at runtime.

```powershell
python -m pip install --no-index --find-links $WheelDirectory --no-build-isolation ".[smoke]"
$env:OMP_NUM_THREADS = "2"
$env:MKL_NUM_THREADS = "2"
python -B -m unittest discover -s tests -v
```

If psutil and PyTorch live in separate interpreters, run the command above with PyTorch and run `python -B -m unittest discover -s tests -p test_supervisor.py -v` separately with psutil. A skipped monitor fixture alone is insufficient. Tests use synthetic tensors and temporary files. The numerical checks compare the deployed dual to an independent primal recomputation and verify an explicit counterexample for signed stopping.

The optional [original Bug2Eval guide](BUG2EVAL.md) and [two new preservation controls](BUG2EVAL03.md) give the pinned source and offline commands for all seven before/after pairs. The [two question controls](BUG2EVAL04.md) bring the total to nine. The [five v0.5 pairs](BUG2EVAL05.md) bring it to 14, including two reduced historical failures and three controlled mutations. Regular tests validate the contracts without executing Bug2Eval. The additional [timeout scoring control](TIMEOUT05.md) was added after the run and brings the review total to 15. Use the pinned checkout for all pairs.

```sh
python -B tools/bug2eval_cases.py ../bug2eval
python -B tools/bug2eval03.py ../bug2eval
python -B tools/bug2eval04.py ../bug2eval
python -B tools/bug2eval05.py ../bug2eval
python -B tools/timeout05.py ../bug2eval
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

## 4. Optional native reproduction

The single allowance was consumed. The archive is incomplete and must never be resumed in place. Only after separate human authorization for a new cycle on an idle host, use the [protocol](PROTOCOL05.md), the pinned [worker](../tools/smoke05.py) and a new directory outside this checkout. Set the paths in the following example to trusted local assets. The seed-201 B_gate file is required only by the comparison harness. Its hash is checked before loading. The application needs only Qwen and the runtime library.

```powershell
git clone --branch v0.4.0 https://github.com/jacksonjp0311-gif/ENDOGEN.git ../reference04
if ((git -C ../reference04 rev-parse HEAD) -ne '9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf') { throw "Wrong reference" }
python -B tools/smoke05.py --reference ../reference04 --python $WorkerPython --model $QwenGGUF --ggml-lib $GgmlLibrary --gate $HistoricalBGate201 --out $NewOutput
if ($LASTEXITCODE) { throw "Inspect partial receipts and stop" }
python -B tools/replay05.py --source $NewOutput --history --json
```

The supervisor allows 600 wall seconds and 48 GiB sampled worker-tree RSS, with a 590-second cooperative deadline. The worker imports local v0.4 code only after checking the package against the pinned manifest. The independent recount uses NumPy and no model. A separate replay of these saved measurements requires no additional native run. The [pre-load debit](PRELOAD04.md) belongs to v0.4 only. Verifying the original frozen software requires the full Git repository.

## Rollback and limits

Check out tag `v0.4.0` in another directory to restore the prior prototype. No state migration is required. Keep evidence and test streams separate from the original checkout. The live console's `/rollback` restores one local numerical snapshot and consumes it. This operation never changes model weights or IWT. The supervised test uses synthetic temporary streams and leaves the previous releases intact.
