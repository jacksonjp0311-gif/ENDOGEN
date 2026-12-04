"""Offline, assertion-specific functional checks for ENDOGEN. No agent execution."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "evidence/bug2eval"
PIN = "8b794dec92a41a3c974f378517b229cbe6c816d1"
BASE = "dc584baadf7867c7fe23969d795214a2300a5b13"
OLD_READER_SHA256 = "e1a07984d71b7921988c523390b6752883db29a773b9609b7dfad275b985bb03"
ARGV = ["python", "-B", "verify.py"]
PROTECT = ["verify.py", "endogen/__init__.py"]
CONTROLS = {
    "serialization": (
        "persistence.py", "return self._read()[0]", "return self._read()[1]",
        """from pathlib import Path
from tempfile import TemporaryDirectory
from endogen.persistence import DiskStore
with TemporaryDirectory() as folder:
    def reopen():
        return DiskStore(Path(folder), "alpha", "fixture", 8)
    old, new = bytes(range(8)), bytes(range(8, 16))
    reopen().save(old, None)
    reopen().save(new, old)
    if reopen().load() != new:
        raise AssertionError("serialization regression")
"""),
    "isolation": (
        "persistence.py",
        'stem = sha256(stream.encode("ascii")).hexdigest()',
        'stem = sha256(profile.encode("ascii")).hexdigest()',
        """from pathlib import Path
from tempfile import TemporaryDirectory
from endogen.persistence import DiskStore
with TemporaryDirectory() as folder:
    a, b = (DiskStore(Path(folder), name, "fixture", 8) for name in ("alpha", "beta"))
    if a.path == b.path:
        raise AssertionError("isolation regression")
    a.save(bytes(8), None)
    b.save(bytes([3])*8, None)
    if a.load() != bytes(8) or b.load() != bytes([3])*8:
        raise AssertionError("isolation regression")
"""),
    "revision": (
        "bank.py", "old = groups.get(tag, slice(0, 0))",
        'if tag in groups:\n            return "ok"\n        old = groups.get(tag, slice(0, 0))',
        """import torch
from endogen.bank import Bank
bank = Bank()
u = torch.eye(2, 62)
v = torch.zeros(2, 2049)
v[:, -1] = torch.tensor([-1., 1.])
new = v[1:].clone()
new[0, 7] = 1.
if bank.write(5, u, v) != "ok" or bank.write(5, u[:1], new) != "ok":
    raise RuntimeError("fixture setup failed")
if bank.n != 1 or not torch.equal(bank.V, new) or bank.read(5, u[1], 1)[3]:
    raise AssertionError("revision regression")
"""),
    "termination": (
        "reader.py", 'return -1. if status == "ok" and next_member and confidence > 0 else 1.',
        'return 1. if raw_end > 0 else -1.',
        """from endogen.reader import stop_signal
class Pair:
    def read(self, query, p):
        return (None, 0., .2, p == 1, "ok" if p == 1 else "missing")
# Opposing signed predictions at two consecutive ordinals.
signals = [stop_signal(Pair(), (), p, True, sign) for p, sign in enumerate((1., -1.))]
if signals != [-1., 1.]:
    raise AssertionError("termination regression")
"""),
}
NAMES = (*CONTROLS, "punctuation")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf8", newline="\n")


def git(root, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(root), *args])


def setup(checkout):
    require(git(checkout, "rev-parse", "HEAD").decode().strip() == PIN and
            not git(checkout, "status", "--porcelain"), "Use a clean pinned Bug2Eval checkout")
    sys.path.insert(0, str(checkout.resolve() / "src"))
    import bug2eval
    require(bug2eval.__version__ == "0.1.3" and
            Path(bug2eval.__file__).resolve().is_relative_to((checkout/"src").resolve()),
            "Wrong Bug2Eval package")
    # The Windows Python redirector can resolve 'python' to the base executable.
    # Pass the calling interpreter's installed dependencies to the child, never
    # a private executable path in the archived command.
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    os.environ["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(
        sysconfig.get_path(k) for k in ("purelib", "platlib")))
    os.environ["PYTHONNOUSERSITE"] = "1"
    os.environ["PYTHONOPTIMIZE"] = "0"


def snapshots(name, archived=None):
    if name == "punctuation":
        module = "endogen/reader.py"
        before = git(ROOT, "show", BASE + ":" + module) if archived is None else archived[module]
        require(sha(before) == OLD_READER_SHA256, "Unexpected v0.1.0 reader")
        after = (ROOT/module).read_bytes()
        verifier = (ROOT/"tools/punctuation_case.py").read_bytes()
    else:
        filename, original, replacement, verify = CONTROLS[name]
        module = "endogen/" + filename
        after = (ROOT/module).read_bytes()
        if filename == "persistence.py":
            # Replay the original v0.2 fixture even after the v0.11 rollback fix.
            # Recover the unmutated bytes from the archive, then check a fixed digest.
            if archived is None:
                after = git(ROOT, "show", "2da308413fc3279f9e727a2757df69de6e3bcc83:"+module)
            else:
                require(archived[module].count(replacement.encode()) == 1, "Persistence fixture drift")
                after = archived[module].replace(replacement.encode(), original.encode(), 1)
            require(sha(after) == "762bdc04245b758c1ba5ab33507430ff49642f9baaa0b9e6c00bcd8497478350",
                    "Historical persistence digest mismatch")
        require(after.count(original.encode()) == 1, "Mutation site drift")
        before = after.replace(original.encode(), replacement.encode(), 1)
        verifier = verify.encode()
    common = {"verify.py": verifier, "endogen/__init__.py": b""}
    require(before != after, "Non-discriminating sources")
    return module, [dict(common, **{module: content}) for content in (before, after)]


def unpack(path):
    """Read only plain files for byte comparison. Bug2Eval owns workspace extraction."""
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        require(len(members) == 3 and all(m.isfile() for m in members), "Unexpected snapshot")
        return {m.name: archive.extractfile(m).read() for m in members}


def normalize(path, wanted):
    """Freeze archive metadata without modifying any captured source bytes."""
    require(unpack(path) == wanted, "Captured source drift")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for filename, payload in sorted(wanted.items()):
            info = tarfile.TarInfo(filename)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    with path.open("wb") as out:
        with gzip.GzipFile(filename="", fileobj=out, mode="wb", mtime=0) as f:
            f.write(buf.getvalue())
    require(unpack(path) == wanted, "Changed file bytes")


def capture(dest, name):
    from bug2eval.capture import capture_directories

    module, pair = snapshots(name)
    kind = "reader mechanism" if name == "punctuation" else "injected functional control"
    title = f"ENDOGEN {name} · {kind}"
    with TemporaryDirectory() as scratch:
        work = Path(scratch)
        for part, data in zip(("before", "after"), pair, strict=True):
            (work/part/"endogen").mkdir(parents=True)
            for filename, payload in data.items():
                (work/part/filename).write_bytes(payload)
        capture_directories(before_dir=work/"before", after_dir=work/"after", output=dest,
                            case_id=name, title=title, verify_argv=ARGV, timeout_sec=60,
                            prompt_text=title, protected_paths=PROTECT)
    # Directory-pair capture writes local paths. Replace those two fields before publishing.
    metadata = json.loads((dest/"metadata.json").read_bytes())
    metadata["source"] = dict(kind="directory_pair", before="before", after="after",
                              changed_files=[module])
    for part, data in zip(("before", "after"), pair, strict=True):
        art = metadata["artifacts"][part]
        file = dest/art["path"]
        normalize(file, data)
        art.update(sha256=sha(file.read_bytes()), bytes=file.stat().st_size)
    prompt = dest/"prompt.md"
    prompt.write_bytes((title+"\n").encode())
    metadata["artifacts"]["prompt"].update(sha256=sha(prompt.read_bytes()), bytes=prompt.stat().st_size)
    write_json(dest/"metadata.json", metadata)
    (dest/"README.md").unlink()  # Generated generic workflow directions are out of scope.


def inspect(dest, name):
    meta = json.loads((dest/"metadata.json").read_bytes())
    # Validate the manifest digest before reading any archived member.
    old = dest/"artifacts/workspace_before.tar.gz"
    require(sha(old.read_bytes()) == meta["artifacts"]["before"]["sha256"], "Before hash mismatch")
    module, pair = snapshots(name, unpack(old))
    require(meta["case_id"] == name and meta["schema_version"] == "1.0" and
            meta["verification"] == dict(argv=ARGV, protected_paths=PROTECT, timeout_sec=60),
            "Unexpected verifier")
    record = {"module": module, "verifier_sha256": sha(pair[0]["verify.py"]),
              "kind": "mechanism fixture" if name == "punctuation" else "controlled mutation"}
    for i, part in enumerate(("before", "after", "prompt")):
        art = meta["artifacts"][part]
        filename = "prompt.md" if part == "prompt" else f"artifacts/workspace_{part}.tar.gz"
        require(art["path"] == filename, "Unexpected filename")
        path = dest/filename
        require(sha(path.read_bytes()) == art["sha256"] and
                path.stat().st_size == art["bytes"], "Artifact hash or size drift")
        if part != "prompt":
            require(unpack(path) == pair[i], "Snapshot disagrees with expected source")
            record[part] = dict(archive_sha256=art["sha256"], module_sha256=sha(pair[i][module]))
    return record


def check_result(name, result):
    require(result["valid"] and result["verifier_integrity"]["intact"] and
            result["before"]["exit_code"] == 1 and result["after"]["exit_code"] == 0 and
            all(not result[s]["timed_out"] and result[s]["argv"] == ARGV for s in ("before", "after"))
            and result["before"]["stderr"].strip().endswith("AssertionError: "+name+" regression"),
            f"{name} did not reproduce the expected failure and repair")
    return dict(before_exit=1, after_exit=0, failure=name+" regression", protected=True,
                timeouts=False)


def validate(dest, name):
    from bug2eval.models import load_case
    from bug2eval.runner import validate_case

    data = inspect(dest, name)
    result = validate_case(load_case(dest))
    data["validation"] = check_result(name, result)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Clean local Bug2Eval checkout at "+PIN)
    parser.add_argument("--capture", type=Path, help="Write new case directories to a nonexistent path")
    args = parser.parse_args()
    setup(args.checkout)
    root = args.capture or ARCHIVE
    if args.capture:
        root.mkdir(parents=True, exist_ok=False)
    report = dict(bug2eval_commit=PIN, version="0.1.3", license="MIT", argv=ARGV, cases={})
    for name in NAMES:
        if args.capture:
            capture(root/name, name)
        report["cases"][name] = validate(root/name, name)
        print(name, "expected assertion detected, reference passed", flush=True)
    receipt = root/"receipt.json"
    if args.capture:
        write_json(receipt, report)
    else:
        require(json.loads(receipt.read_bytes()) == report, "Validation receipt mismatch")


if __name__ == "__main__":
    main()
