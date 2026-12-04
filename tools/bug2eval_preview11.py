"""Post-freeze developer regression for plain-text preview. No bank or model access."""
import argparse
import json
from pathlib import Path
import tarfile
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter


ARCHIVE = adapter.ROOT / "evidence/preview11"
BASE = "216597db42c5f3f44ae68a7fd5d5e00fc99322a0"
NAME = "single_word_preview"
MODULE = "endogen/preview.py"
TITLE = "ENDOGEN single-word preview with scope off"
PINNED = {
    "endogen/preview.py": "bde22ed7ebf6fdb641d51ef8252bbd4f53a684380fea5b8531ff001ae7e862f4",
    "endogen/ask.py": "9a7434ac12ff82df1c5cf49790f88acbe44e78cd39b23e8f859e521c49815e4f",
    "endogen/dialog.py": "c6456168c842354368615b5b2bc4c1b82659bd35cb3962ecf162b79edc9ec169",
    "endogen/requests07.py": "a46a48c66044317b94cc48345bf9b24720a214832ec28500138297423cbb0920",
    "endogen/routing11.py": "d7543001d8cba36ace905df758317e3ff5f9c0aed97be5cf81a91da3dc79e313",
    "endogen/line.py": "7e1b56bc0b0d1e4c385a48d0fd3b56e957609670529b447f91a081377b606257",
    "endogen/intent11.py": "74a3d3d67c891b4be3d54f5b49e1d8c7fdc94bbccdab12030c5e24108f0cbed4",
    "endogen/intent10.py": "e41dcc5fcb61afe674e81f4bb0baf770e82b512953d2d3d44e6b6a9eb8b20900",
    "endogen/context09.py": "381efcec2fa78426b1ccf1b26da4c4b93c598ee2808bbf260bd5324f33106b8c",
    "endogen/scope08.py": "d6bc821d013c1e3f1ea3a33cc6c0c6212893a9a92da3a78414761559952a10f3",
}
MARKER = b'            action = "/complete"\n'
ADDITION = b'            args = command\n'
VERIFIER = b'''from endogen.preview import preview

result = preview("Hello!", enabled=False)
if result == dict(category="invalid", command=None, enabled=False,
                  reason="Unsupported or incomplete request"):
    raise AssertionError("single_word_preview regression")
if result != dict(category="bypass", command="/complete Hello!", enabled=False, lead=None):
    raise RuntimeError("Unexpected preview result")
'''


def snapshots(name, archived=None):
    adapter.require(name == NAME, "Unexpected case")
    before = {"verify.py": VERIFIER, "endogen/__init__.py": b""}
    for path, digest in PINNED.items():
        original = (adapter.git(adapter.ROOT, "show", BASE + ":" + path)
                    if archived is None else archived[path])
        adapter.require(adapter.sha(original) == digest, "Preview reference drift")
        before[path] = original
    after = dict(before)
    adapter.require(before[MODULE].count(MARKER) == 1, "Repair site drift")
    after[MODULE] = before[MODULE].replace(MARKER, ADDITION + MARKER, 1)
    for path in PINNED:
        adapter.require(after[path] == (adapter.ROOT / path).read_bytes(), "Candidate source drift")
    return MODULE, [before, after]


def unpack(path):
    names = {"verify.py", "endogen/__init__.py", *PINNED}
    with tarfile.open(path, "r:gz") as tar:
        members = tar.getmembers()
        adapter.require(len(members) == len(names) and {m.name for m in members} == names
                        and all(m.isfile() and m.size <= 65536 for m in members), "Unexpected snapshot")
        return {m.name: tar.extractfile(m).read() for m in members}


def check(root=ARCHIVE, *, capture=False, execute=False):
    adapter.require(not capture or execute, "Capture requires verification")
    dest = root / NAME
    if capture:
        root.mkdir(parents=True, exist_ok=False)
    with patch.object(adapter, "snapshots", snapshots), patch.object(adapter, "unpack", unpack):
        if capture:
            adapter.capture(dest, NAME)
        metadata = dest / "metadata.json"
        prompt = dest / "prompt.md"
        doc = json.loads(metadata.read_bytes())
        if capture:
            # Replace the shared adapter's default mutation label with the observed case.
            doc["title"] = TITLE
            prompt.write_bytes((TITLE + "\n").encode())
            doc["artifacts"]["prompt"].update(bytes=prompt.stat().st_size,
                                              sha256=adapter.sha(prompt.read_bytes()))
            adapter.write_json(metadata, doc)
        adapter.require(doc["title"] == TITLE and prompt.read_bytes() == (TITLE + "\n").encode()
                        and doc["source"] == dict(kind="directory_pair", before="before", after="after",
                                                  changed_files=[MODULE])
                        and doc["expected"] == dict(before="fail", after="pass", verify_exit_code=0),
                        "Case provenance or verdict drift")
        row = adapter.validate(dest, NAME) if execute else adapter.inspect(dest, NAME)
    if not execute:
        row["validation"] = dict(before_exit=1, after_exit=0, failure=NAME + " regression",
                                 protected=True, timeouts=False)
    row.update(kind="post-freeze developer regression", request="Hello!", enabled=False,
               observed="invalid", expected="bypass", command="/complete Hello!")
    report = dict(parent=BASE, bug2eval_commit=adapter.PIN, version="0.1.3", license="MIT",
                  argv=adapter.ARGV, reference_sha256=PINNED, cases={NAME: row})
    receipt = root / "receipt.json"
    if capture:
        adapter.write_json(receipt, report)
    else:
        adapter.require(json.loads(receipt.read_bytes()) == report, "Receipt drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Trusted Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New destination only. Requires Git history.")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    print(NAME, "verified preview failure and one-line repair")
