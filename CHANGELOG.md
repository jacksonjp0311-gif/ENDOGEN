# Changelog

## 0.1.0 · 2026-12-04

First local engineering release based on the frozen [IWT review commit](https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/76a3f7ada1cb43a47e0bb6ac83530835dbece526).

- Ported the 61-slot active-set bank, shared ordinal addressing, raw reader, structural stopping and hybrid reset probe.
- Added explicit teach, query, replace, forget, rollback, reset, status and ordinary completion commands.
- Added profile-bound stream files, atomic replacement, single-use undo, checksum validation and stale-save checks.
- Verified numerical parity against IWT and preserved its failed forced-exposure gate. Scored 6/8 on a two-context local smoke. The historical B_gate control scored 8/8.
- Corrected Windows supervisor process-tree observation after discovering incomplete memory sampling. The archived peak remains unknown.

**Status remains HOLD.** No production promotion, definitive white paper, backbone modification or generalization claim.
