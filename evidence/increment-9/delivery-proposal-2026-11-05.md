# Increment 9 delivery proposal — 5 November 2026

Direct owner assignment authorizes Repository and Delivery to prepare this
14-path package for content review. Baseline is local main at
`bf6a147dd1dae6183b1b7d93c620182b32a263a1`.
One modified record and thirteen new files are proposed.

## Exact inventory

| Path | Purpose |
|---|---|
| `docs/architecture/build-increment-9.md` | Approved five-check inspection-restore contract |
| `evidence/increment-9/artifacts/owner-export/approval-history.json` | Exact owner synthetic export copy for inspection only; approval-history.json |
| `evidence/increment-9/artifacts/owner-export/manifest.json` | Exact owner synthetic export copy for inspection only; manifest.json |
| `evidence/increment-9/artifacts/owner-export/provenance.json` | Exact owner synthetic export copy for inspection only; provenance.json |
| `evidence/increment-9/artifacts/owner-export/result.csv` | Exact owner synthetic export copy for inspection only; result.csv |
| `evidence/increment-9/artifacts/owner-export/source.csv` | Exact owner synthetic export copy for inspection only; source.csv |
| `evidence/increment-9/delivery-proposal-2026-11-05.md` | Exact inventory, preservation checks and content-review stop |
| `evidence/increment-9/readiness.md` | Original author results, simulated approval case and limitations |
| `evidence/increment-9/reviewed-evidence.json` | Reviewed evidence, historical approvals and observer attribution |
| `evidence/increment-9/sharing-manifest.json` | Exact paths, payload sizes and working/repository hashes |
| `progress/README.md` | MASTER scope, acceptance, owner evidence and I8 closeout history |
| `src/project_local/inspection_restore.py` | Accepted fixed export and inspection-only restore CLI |
| `src/project_local/restore_source.py` | Disposable source adapter and existing UI integration |
| `tests/project_local/test_inspection_restore.py` | Five author checks with simulated approvals |

## Explicit synthetic sharing copies

The five files under artifacts/owner-export are byte-identical copies of the
owner's bounded synthetic export. They include source CSV, exact result CSV,
provenance, historical result approval and the original package manifest.
Their original task identity and expiry are preserved. The export manifest is
distinct from this delivery sharing manifest. These files are proposed explicitly
for inspection sharing. They do not contain a database or procedure approval
store. Historical status_at_export remains approved as recorded; current restore
output is inspection_only, approved_reuse_eligible false and validity not established.

[Reviewed evidence](reviewed-evidence.json) attributes the owner-supplied screenshots
and terminal observations, step-by-step chat assistance, author tests with
simulated approvals and Verification's independent review separately. Owner active
time and precise start/end are unrecorded. The task identity read by Delivery from
the export is not invented owner testimony. The owner expiry
`2026-11-06T16:29:59.789544+00:00` differs from the author's simulated expiry
`2026-11-05T06:17:40.414816+00:00`. Verification's earlier byte comparison
belongs to the author case.

Delivery compared all five owner export files to the existing restored copy,
verified internal manifest sizes/hashes, source/result/provenance/approval identity,
original expiry and expected totals. No tests, restore, lookup or UI ran.
The two I8-pinned sources match the register and delivered blobs exactly.
All 203 prior runtime files match their original hashes and inventory.
The author's 333-file snapshot currently has 332 matches and one later MASTER
acceptance change in progress. Every received file is preserved during Delivery.

I4 remains closed with limitations, not passed. Independent human reproduction
and full-state restore remain unmet. Existing historical approvals, expiries,
state and evidence are preserved. Runtime databases/stores, raw captures,
terminal logs, test output and preservation maps are excluded.

The [sharing manifest](sharing-manifest.json) records thirteen payload hashes,
sizes and expected Git blob identities. Its own hash is reported separately.
Content, hash, source pins, Markdown links/anchors, whitespace, exclusions and
preservation are checked before handoff. Shared allowance begins at14/120 active
minutes, checkpoint60, hard stop120. Final time charge is reported at handoff.
Stop for human content review with an empty index.
