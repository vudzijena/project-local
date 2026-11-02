# Increment 5: isolated CSV checkpoint recovery — approved 2 November 2026

## Authority, outcome and ownership

Direct human approval in MASTER adopts Design and Research's proposal, chat
`01a1668a-d156-7603-b699-14aae727fd80`, turn
`01a19d84-b89f-78c0-8e15-7700f4a17627`, including its eight checks and boundaries.
Purpose: advance R8 durable completion, supported by R6/R9, through explicit
recovery of one prepared CSV result after declared process-interruption windows.
Recovery returns the exact prepared bytes as an UNAPPROVED draft or reports why
it is blocked. It does not restart computation or restore conversation history.

MASTER records the contract and returns this handoff only; no implementation or
Git operations in MASTER. Detailed work belongs to Implementation and Integration
under the owner's direct assignment. Verification reviews separately; human owner
decides acceptance. Increments 1–3 remain accepted. Increment 4 remains CLOSED
WITH LIMITATIONS / NOT PASSED under its original contract. Independent human
reproduction is unmet and is neither replaced nor waived by Increment 5. A/B/C
remain CLOSED; the Python/SQLite architecture remains provisional.

## Frozen scope and boundaries

- Existing registered supplies CSV and Decimal processor only; established total
  31.50. No new task/input type, arbitrary path or model selection.
- New isolated Increment 5 state, without migrating or modifying accepted stores.
  Preserve accepted source/artifact bytes, approvals, expiries, failures, fences,
  candidate evidence and all Increment 4 records/conflicting accounts.
- Persist a checkpoint binding task identity, source/processing context and exact
  prepared artifact bytes before final delivery.
- Explicit recovery command only: no automatic startup redispatch, recalculation
  or approval. Reuse existing permission, artifact validation, review, approval
  and invalidation logic.
- Exclusive task ownership spans preparation, publication and recovery. Refuse
  another writer/recovery while the first writer is active. Limit guarantees to
  the current Windows laptop and one task; no distributed fencing claim.
- Actual child-process interruption must be observed; fabricated database rows
  alone cannot demonstrate crash recovery. Fault injection and mutations occur
  only in new disposable Increment 5 state, never accepted/runtime originals.
- Exclude AI, arbitrary external effects, general workflow recovery, service
  cancellation, new dependencies and framework selection. No arbitrary power-loss,
  disk-durability or general stale-worker protection qualification follows.

## Eight approved acceptance checks

1. Normal execution still produces the established 31.50 CSV as an unapproved draft.
2. Interrupt an isolated child process after checkpoint persistence but before
   publication; a fresh process recovers the exact prepared bytes with calculation
   count remaining one.
3. Interrupt after publication but before completion recording; recovery recognizes
   matching output and finalizes the same task without another artifact or calculation.
4. Repeating recovery is idempotent: same task/artifact, unchanged calculation count.
5. Missing/corrupt checkpoint, changed source/context, mismatched output or ambiguous
   state blocks without overwrite or recomputation.
6. Denied actors cannot inspect or recover protected content. A second writer/recovery
   attempt is refused while the first writer remains active.
7. Recovery never approves output. Review and explicit approval remain separate;
   later reuse retains existing checks.
8. Run affected regressions and preservation checks. Verification distinguishes
   author-run interruption tests from independently executed checks.

## Bounded implementation handoff and allowed paths

Inputs: accepted I1–I3 code/contracts/evidence, this approved proposal and existing
registered fixtures. Implementation must record exact starting file identities,
task/state mapping, checkpoint boundaries and writer-exclusion approach before
dependent work; MASTER makes no fresh Git baseline claim here.

Detailed implementation owner: Implementation and Integration, sole writer for
minimal `src/project_local/` integration/operator instructions and relevant
`tests/project_local/` checks. Existing fixtures remain read-only. New author
evidence: `evidence/increment-5/readiness.md`. New state, bounded fault captures,
preservation snapshots and disposable artifacts ONLY under ignored
`.local/project-local/increment-5/`. Append technical mapping/checkpoints to this
contract without changing approved acceptance, scope or budget. MASTER retains
progress/decision ownership. No edits to prior evidence/manifests/runtime stores,
candidate directories, ignore/attributes or external workflow packages.

Use adopted focused inspection -> minimal implementation -> test -> fix -> retest
instructions; do not execute/bootstrap the external package. Explain the new
behavior briefly and retain manual review/approval stops. Simulated test approvals
must remain distinct from real owner authority. Later repository delivery requires
separate human authorization; no staging, commit or push is released here.

## Shared allowance, calls, deadlines and stops

New 120 SHARED ACTIVE minutes for implementation, fault checks, fixes, Verification,
coordination and reporting. Checkpoint at 60; initial evidence target by 90; hard
stop at 120. Charge MASTER scope reading/recording/handoff conservatively 3 minutes,
leaving at most 117 before detailed work. Record intervals and conservative charges;
unrecorded human/other effort is not zero and no phase renews this allowance.
Preserve earlier increment ledgers separately, including unresolved I4 accounting.
No technically enforced platform-credit/spending limit is asserted.

ZERO live AI and ZERO runtime model metadata calls. No model/client initialization,
preflight, service changes, installation, external fallback or paid calls. Existing
deterministic bounds: 60 seconds per operation; local metadata-store operations
10 seconds. These are not general OS cancellation guarantees.

Stop at completion or 120; also stop if ownership guarantees cannot be established
within scope, dependencies/frameworks are required, accepted state would change,
sensitive data appears, effects are ambiguous or criteria/scope would expand.
Preserve failed cases and observations; no automatic extension or weakened tests.
Return evidence for separate Verification and human acceptance. No broader recovery,
reproduction pass or full-system acceptance may be inferred from this increment.

## Implementation mapping before code — 2 November 2026

I&I starts13:46:31 Toronto under direct owner assignment; carry MASTER3/120,
checkpoint60/handoff target90/stop120. Preserve original current files by read-only
hash map in ignored I5, including I4 closed records/conflicting accounts; no Git
operation needed. Source/fixture bytes and old stores never mutated by new route.

New same-CLI mutually-exclusive mode --checkpoint-csv: fixed supplies-v1 only.
request creates one task in .local/project-local/increment-5/supplies-v1; recover
is explicit, no ID/path/model override. Existing review/status/approve/repeat/revoke
use actual task ID. No other task/AI route. Existing modes remain unchanged.
New checkpoint.py owns service/metadata adapter; existing Decimal calculate and
inherited CSV binding/review/approval/reuse predicates retained. New I5-only schema
uses existing requests/totals_runs plus checkpoints, version5; NO old migration.

Task writer exclusion: stdlib msvcrt nonblocking byte-range lock on one fixed
.writer.lock file, held by an open handle through permission-checked preparation,
checkpoint commit, publication/completion and explicit recovery; lifecycle calls
also take it. Windows-only. Do not infer liveness from PID/age or delete lock files.
Kernel releases lock after observed child termination; second writer/recovery is
refused while first is paused. No distributed or arbitrary stale-worker fencing.

State: one request ID, computing -> prepared -> draft (approval null). Attempt1
committed BEFORE Decimal calculation. Checkpoint commit atomically stores exact
UTF-8 CSV BLOB/hash, canonical task/context digest, generated hash and prepared
state. Fault boundaryA is AFTER that commit BEFORE output publication. Publish
via exclusive-create final artifact, write/flush/fsync/close, never overwrite.
Fault boundaryB is AFTER publication BEFORE draft completion commit. Both windows
use real child processes paused by private test callback, then parent terminates
and waits for actual exit. Production CLI exposes no fault-injection flags.

Fresh recovery validates permission, exclusive ownership, one-task/accounting/
schema/state, original binding/current fixed source, checkpoint identity/body/hash
and metadata agreement before publication. Prepared+absent output -> publish SAME
bytes; prepared+matching output -> finalize SAME task; draft+matching output and
no approval -> idempotent no-op. Missing/corrupt checkpoint, mismatched/partial
output, changed source/context, computing/unresolved or approved/revoked state ->
block without overwrite, downgrade, recalculation or approval. Crash before
checkpoint/during partial publication is outside declared recovery windows and
blocks safely. New request cannot regenerate ineligible/ambiguous existing work.

Real-child tests capture PID/boundary/exit, bytes/checkpoint/counters and active
lock refusal. All new fixtures/mutations/captures only I5. No fake-row-only crash
claim; injected invalid-state tests are labelled separately. No power-loss/disk
durability qualification from fsync/SQLite commit. Owner quality review and exact
explicit approval remain separate; tests use SIMULATED approvals, no owner approval.

## Author handoff checkpoint — 2 November 2026

Initial implementation ready for Verification, NOT accepted. Full155 tests passed
(132 existing +23 I5); then2 real-child tests passed after test-only retained-body/
approval-null evidence assertions. Both actual child interruptions observed exit1;
fresh processes recovered identical saved bytes with count1, draft/approval NULL,
no AI or metadata calls. Existing-published recovery performed0 publications;
repeated recovery is no-op. Active second writer/recovery refused before store
open.204/204 protected hashes and all original I1–I4 inventories unchanged. Failure/
fix history, exact identities, raw captures and qualification limits in readiness.

Shared charge29m (MASTER3 + I&I conservative26 including handoff tail), at most91m
remain of120, less unknown human/other work. Checkpoint60 after31 more shared
active minutes, hard120. Initial evidence target90 met. Stop for sequential
Verification/human acceptance; no actual owner approval or broad recovery claim.
