# Increment 7 delivery proposal — 3 November 2026

Repository and Delivery prepared the accepted two-input CSV procedure package
for owner content review. The baseline is local main at
`8f00163761dcf0913aa5ac80e2bc1470cd3ff05b`. The package contains exactly
14 paths, five modified and nine new.

Procedure approval authorizes admission of new work. Result approval separately
authorizes reuse of reviewed output bytes. Procedure revocation blocks future
admission while eligible approved results remain reusable. The
[reviewed evidence](reviewed-evidence.json) separates the owner-reported
walkthrough, 89 author-run affected tests with simulated approvals and
Verification's independent review. Missing owner walkthrough details remain
unrecorded.

I4 remains closed with limitations, not passed. Independent human reproduction
remains unmet. Prior stores, approval records and expiries are preserved.
Runtime stores, raw captures, logs and preservation maps stay local.

| Path | Purpose |
|---|---|
| `docs/architecture/build-increment-7.md` | Approved five-check contract |
| `docs/architecture/decisions.md` | MASTER scope and acceptance |
| `evidence/increment-7/delivery-proposal-2026-11-03.md` | Exact inventory and review handoff |
| `evidence/increment-7/readiness.md` | Author results, earlier failure and limits |
| `evidence/increment-7/reviewed-evidence.json` | Concise synthetic evidence and attribution |
| `evidence/increment-7/sharing-manifest.json` | Inventory, sizes and hashes |
| `fixtures/synthetic/increment-7/office-v1.csv` | Registered fictional office input |
| `progress/README.md` | MASTER acceptance and walkthrough attribution |
| `src/project_local/csv_totals.py` | CSV adapter extension points |
| `src/project_local/desktop.py` | Frame access for I7 controls |
| `src/project_local/desktop_model.py` | Desktop adapter configuration |
| `src/project_local/procedure.py` | Procedure admission and separate result lifecycle |
| `src/project_local/procedure_desktop.py` | I7 desktop entry point and controls |
| `tests/project_local/test_procedure.py` | Author procedure and mapped-window checks |

The [manifest](sharing-manifest.json) records SHA-256 and expected Git blob
identities for thirteen payloads. Its own hash is reported at handoff.

Delivery checked the received source and synthetic fixture identities, office
arithmetic, retained test totals, unchanged Decimal processor source, Markdown
links, whitespace and exclusions. The author baseline comparison matched 297
of 302 files. The five differences are the three approved source changes and
the later MASTER progress/decision records. All 188 historical runtime hashes
and paths matched. Delivery did not execute tests or open stores as databases.

The shared ledger starts at 18/120 minutes with a checkpoint at 60. Delivery
reports its charge at handoff and stops at content review with an empty index.
