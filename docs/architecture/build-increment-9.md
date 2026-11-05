# Increment 9: isolated inspection-only CSV restore — approved 4 November 2026

Direct owner approval in MASTER adopts Design and Research proposal turn
`01a1a9db-84c8-7972-a35c-5826b5ffe8fb`. Use delivered implementation baseline
`bf6a147dd1dae6183b1b7d93c620182b32a263a1`. Account separately for the intentional
local I8 delivery closeout in [progress](../../progress/README.md#increment-8-delivery-closeout):
38/90 recorded active minutes, walkthrough time and assistance unrecorded. Do not
discard that closeout or treat it as delivered baseline content. MASTER makes no
fresh Git baseline claim. Implementation and Integration owns detailed work;
Verification reviews separately and the owner decides acceptance.

## Scope and authority boundary

One offline export and isolated restore of one newly reviewed synthetic I7 CSV
result from disposable state. Export only its source, exact artifact bytes and
bounded provenance and approval-history records. Restore into a fresh, explicitly
assigned location; let the operator inspect or save a copy through one local
command. Use a fixed file list, bounded sizes and a separately retained reviewed
manifest digest. No runtime database copy, restore into an existing store,
arbitrary paths or general backup system.

Restored output is inspection-only and ineligible for approved reuse. The original
approval and expiry are historical evidence; restore cannot establish current
validity or absence of revocation since export. No automatic renewal, new procedure
approval, computation or dispatch. A pass would establish exact artifact recovery
only for the tested package. I4 remains closed with limitations; independent human
reproduction and full-state restore remain unmet.

## Five approved acceptance checks

1. Export only allowed synthetic files; record source and artifact hashes, procedure identity, separate result approval history and original expiry.
2. In a separate process, restore to an empty location with the original task store unavailable to the restore command. Inspect exact CSV bytes and matching provenance. Observe zero calculations and zero model or network calls.
3. Reject denied actors before content reads. Reject missing, altered, unexpected or oversized files, a manifest mismatch and any destination collision. Leave no usable partial restore or overwritten files.
4. Show the recovered artifact as inspection-only. A formerly approved result must not become eligible for approved reuse merely because it was restored.
5. Verify existing stores, approvals, expiries and evidence remain unchanged. Preserve `docs/architecture/decisions.md` and `evidence/increment-7/reviewed-evidence.json` byte for byte against the [I8 register](build-increment-8.md), and recheck that the I8 lookup succeeds. Record I9 in this separate contract and the assigned progress record only; never append to either pinned source.

## Implementation handoff, budget and stops

Before dependent work, confirm baseline and local-closeout identities, freeze the
fixed package list, limits and isolated destination. Limit new code and checks to
minimal local integration under `src/project_local/` and `tests/project_local/`;
author evidence in `evidence/increment-9/readiness.md`, disposable state, export,
restore and raw captures only under ignored `.local/project-local/increment-9/`.
Preserve existing backend approval semantics and prior evidence. Keep actual human
approval separate from simulated test approval; this scope decision approves no
artifact. MASTER owns the progress entry and performs no implementation.

120 shared active minutes for preparation, implementation, checks, fixes,
Verification, owner walkthrough and reporting. Checkpoint 60, initial evidence
target 90, hard stop 120. Conservative MASTER charge: 3 minutes for recording and
verification; at most 117 remain less unrecorded effort. Zero live AI, runtime
model metadata or external calls. No renewed phase allowance.

Stop at completion, the cap, preservation mismatch, ambiguous authority, sensitive
content, inability to isolate the destination, or any need for a dependency, schema
migration or broader restore scope. No implementation, chat dispatch or Git
operations in this MASTER recording step.
