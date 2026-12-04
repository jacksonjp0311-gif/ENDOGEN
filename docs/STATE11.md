# Saved state and recovery in v0.11

Use synthetic facts in a private local directory. **Numerical representations are not encryption.** Treat the bank, undo data, temporary files, backups and any terminal transcripts as sensitive. The checksums detect accidental damage. Anyone able to rewrite the files can also recompute the checksums. Stream names separate cooperating sessions and confer no access rights.

## Operator workflow

1. Check the directory, stream name, model and library before opening a stream. An absent file creates an empty bank. A wrong name can therefore look like lost memory. Use `/status` and check a known synthetic fact with `/query`.
2. Use `/teach` for a new binding and `/replace` for a correction. Check the returned status. Use `/reset` to reopen saved state within the session. Exit and relaunch with the same arguments to check recovery across processes. Conversation scope starts off on launch.
3. To undo a mistaken retained change, issue `/rollback` before any further write. A successful rollback consumes its only predecessor. Check the result with a fresh query. A status indicating quarantine changed also warrants inspection.
4. Use `/forget` to delete a binding and discard the **entire stream's** undo snapshot. Verify abstention and check a different binding. Logical deletion does not guarantee secure erasure. Backups, filesystem history, old copies and logs can retain information.
5. After an interruption, reopen and inspect before issuing another change. A lost response can occur after a commit. On a conflict, reload and reconcile with the latest state. On a checksum, profile or validation error, stop writes and preserve the affected files privately. Check the original stream and model configuration. If necessary, use a known-good backup in a separate directory or start an independent stream. Restoring a backup can revive deleted assertions. Never promote a pending file by hand.

## What the checks cover

The session stores a 515,684-byte active payload. A 49-byte header and a 32-byte SHA-256 digest bring the current-only file to 515,765 bytes. With one earlier payload the file occupies 1,031,449 logical bytes. The empty lock sidecar remains in place. A staged replacement temporarily requires space for another file. These figures exclude filesystem allocation, process memory and model files.

Cooperating operations take a per-stream lock. A save compares the expected current bytes against the committed bytes. This detects differing content without tracking intervening changes that return to identical bytes. The writer flushes and syncs the staged file before replacing the destination. The next lock holder discards orphan stages. These tests simulate failures **before** replacement. They do not establish physical power-loss durability, directory-entry persistence, network filesystem behavior or simultaneous-writer fairness.

The v0.10 checked session could commit an invalid predecessor before discovering the error while decoding it. The reproducer supplies a malformed numerical payload through the lower-level storage API, then saves a valid current payload over it. Both copies have a valid outer checksum. This models a faulty lower-level writer. Ordinary single-bit damage already fails the envelope check. The v0.11 session validates the predecessor under lock before replacing the good file. In the synthetic regression, the failed rollback left the complete envelope unchanged and the current answer remained readable. Seven of eight tests passed before this repair. All eight passed with the same verifier after repair.

## Reproduce without a model

From the repository root with the test dependencies installed, run

```sh
python -B -m unittest discover -s tests -p test_integrity11.py -v
```

The eight checks use the checked session, real numerical bank, explicit command dispatcher, temporary files and a synthetic vocabulary head. They cover precommit sync and replace faults on revision, deletion and rollback, partial and complete orphan stages, stale transactions, duplicate and missing operations, single-use undo, deletion through a later undo, stream substitution, payload and digest damage, model and library mismatch, malformed undo and ordinary completion bypass. Reopening here constructs another session in the same process. Native Qwen recall, real process restart, conversational routing and forced-exposure preservation require separate evidence.
