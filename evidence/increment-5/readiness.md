# Increment 5 initial implementation — 2 November 2026

Status IN PROGRESS, not accepted. Direct owner authorization; frozen eight checks,
paths, state/lock/boundary mapping appended BEFORE code in
[contract](../../docs/architecture/build-increment-5.md). I&I sole writer; no
subagents/chat messages/Git operations. Design proposed scope is not broadened.
I1–I3 accepted stores/evidence remain protected; I4 CLOSED WITH LIMITATIONS /
NOT PASSED, independent human reproduction remains unmet. Preserve conflicts and
unresolved I4 effort; do not relabel it through I5.

Shared120m ledger: MASTER3 carried; I&I interval starts13:46:31 Toronto. Includes
reading/design/code/tests/fault checks/fixes/evidence/report. Checkpoint60,
initial evidence target90, hard120; later Verification/coordination same pot.
Unknown human/other effort not zero. No model waiting/live AI/runtime model
metadata or installation. Platform credits not a technically enforced limit.

Starting file hashes in ignored I5 preservation-before.json; pre-change CLI,
operator README and contract copies retained there. No original writes or schema
migration. Current runtime/platform Windows/Python stdlib; scoped lock guarantees
will be tested by ACTUAL child process interruption, not fabricated rows alone.

## Implementation result — ready for separate Verification, NOT accepted

New checkpoint.py service and minimal --checkpoint-csv CLI mode implement ONLY
fixed supplies-v1 in new I5 state. Existing request/review/approval/reuse algorithms
and all old stores remain unchanged. New status computing -> prepared -> draft;
attempt1 committed before Decimal calculation. Checkpoint transaction binds exact
CSV BLOB/hash, canonical task/source/processor/policy context digest, generated
hash and prepared state. Explicit recover publishes saved bytes if not published,
or recognizes matching output before finalizing same task. Repeated recovery
changes no state/artifact. Recovery never computes or approves. Existing explicit
approval/reuse/expiry/revocation remain separate. All test approvals SIMULATED.

Kernel-held msvcrt nonblocking byte-range ownership covers store setup through
checkpoint/publication/finalization/recovery; lifecycle operations take same lock.
No PID-age heuristic or file deletion takeover. New schema5 only in I5; no old
migration. One task per fixed store, unknown/orphan/multiple accounting blocked.
Missing/corrupt/oversize checkpoint, source/context drift, mismatched output,
completed missing output, unresolved/computing/approved/revoked/conflicting state
blocks without overwrite, recomputation or approval downgrade. Checkpoint payload/
metadata reads bounded; exclusively create output, flush/fsync/close before final
completion. Incomplete SQL transaction rolls back before recording unresolved.

### Executed checks / failures / fixes

1. First focused run16 tests in4.960s: FAILED(errors13). Errors included fixture
   SQLite connections left open by `with connect` (does not close connections),
   Windows cleanup errors and trying to read the actively byte-locked lock file
   for a content snapshot. This was not a passing crash demonstration. Original
   tool output was truncated, not separately saved in full; failure summary here
   and tool history retained. No original project/store changed. Failed temporary
   fixture remnants were not manually reset to disguise the run.
2. Fixed fixture connections using explicit closing; snapshots exclude lock file
   (not meaningful task data, Windows correctly denies reads of its locked byte).
   Competing-process/active-PID/zero-store-open assertions unchanged. Retest16 PASS
   in7.107s. Durable raw output focused-retest-1.txt under ignored I5.
3. Added bounded checkpoint reads, internal root protection and additional corrupt/
   identity/expiry negatives: focused20 PASS in8.240s (focused-retest-2.txt).
4. Inspection tightened transaction rollback and extra-artifact ambiguity, added
   actual approved-byte tamper/no-retry tests: full **155 PASS in20.775s**.
   This includes ALL132 existing I1–I3 tests and23 new I5 checks. Raw output
   full-regression-1.txt. No existing acceptance weakened or source fixture edited.
5. Added independent publication-call observations to strengthen already-published
   no-republish evidence: full **155 PASS in15.436s** (full-regression-final.txt).
6. Retained full prepared/published bytes and metadata, independently queried stored
   draft/approval-null after recovery. Only those2 affected real-child tests rerun:
   **2 PASS in5.251s** (real-child-final.txt). Application source unchanged after
   full155 run; test-only evidence/assertion additions verified by targeted rerun.
7. Actual CLI --help executed, showing explicit recover/mode. No production fault
   flags, arbitrary path or generation route. Legacy modes remain regression-tested.
8. AST/identities and original preservation checked. A checker incorrectly assumed
   new README section was a prefix; it is inserted after an existing annotation.
   Initial newline-normalization diagnosis was wrong. Failed repair assertion
   stopped BEFORE any write. Corrected checker confirms ONLY authorized insertion;
   prior README bytes and all eight original contract checks preserved exactly.
   No application changes or tests repeated for that checker correction.

### Actual child-process evidence (latest retained run)

| Window | Live writer PID | Kill/observed exit | Fresh recovery PID | Task ID | Recovery publication calls |
|---|---:|---|---:|---|---:|
| Checkpoint COMMITTED, BEFORE publication | 3848 | Popen.kill; waited; exit1 | 26788 | 45b46d67-e879-48d2-8acf-0fa4df61db29 | 1 |
| Publication CLOSED/fsynced, BEFORE completion commit | 39156 | Popen.kill; waited; exit1 | 29036 | 958ee1ef-3bef-41d5-a463-32a5664972f0 | 0 |

Private worker invokes real CLI main/parser with ONLY internal fixture constructor
substitution for assigned I5 directory/callback. No production path/fault flag.
Child actually calculates/checkpoints/publishes as applicable, prints an acknowledged
boundary and pauses while HOLDING writer lock. Parent verifies still alive,
checkpoint bytes and prepared DB status. Parent starts SEPARATE request AND recover
processes while writer remains alive: each exit2/writer-active refusal, zero store
openings/protected reads/calculation/publication. Active task/artifact snapshot
unchanged. Only then parent terminates owned child and waits for actual exit.
No shared service/third-party process killed. This is actual termination evidence,
not fake rows or a Python exception passed off as process interruption.

After exit, fresh process acquires released ownership and recovers same task.
For first window output absent -> one publication of saved checkpoint bytes.
For second, existing matching output -> ZERO publications. Across each entire
scenario exactly ONE actual calculation event and ONE actual publication event.
Persisted calculations remain1, dispatches/responses0/0. Direct read-only parent
query AFTER recovery: stored status draft, approval SQL NULL, same ID, model0/0;
checkpoint BLOB unchanged. Recovered file byte-for-byte equals prepared BLOB and
expected CSV; only one artifact. Subsequent fresh-process recover already_complete,
ZERO calculation/publication and unchanged DB/artifact bytes. No auto approval.

Both prepared/output body SHA-256:
`131c0ea08b0a6140c72345519afb21e4ae9800451c44f38566378ec433fe700e`.
Source registry hash unchanged:
`0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c`.
Canonical checkpoint metadata SHA-256 (task-specific, distinct from body hash):

- pre-publication task: a0eae17258ae76bdd690d88b2cb307a828120c70dc672d51051d5d007f470564
- post-publication task: 91fefd69110299b2a62d2192997761879fdc4d6419a4bca93d9829fc4b9f4bd1

Bounded raw captures ONLY ignored I5:
interruption-checkpoint_persisted-3848.json and interruption-published-39156.json
contain actual prepared/published UTF-8 bytes, checkpoint metadata/hash, stored
approval-null observation, active contenders/PIDs/audits, event stream, outcomes
and idempotence observations. Earlier successful run captures preserved too;
their old field checkpoint_sha256 denotes BODY hash, not canonical metadata hash.
Latest captures label checkpoint_artifact_sha256/checkpoint_metadata_sha256 clearly.
Temporary task DB/artifacts cleaned by tests after bounded captures; no original
state was used for fault mutation. Unit invalid-state and Paused-exception fixtures
are separately SIMULATED negatives, not the two actual-process claims.

### Call observations and coverage

23 I5 tests assert9 constructor/preflight/transport aliases never called: main
OllamaClient/SubstituteClient/preflight; module OllamaClient/SubstituteClient/
preflight/exchange; HTTPConnection/socket.create_connection. Real children install
six underlying fail-fast guards BEFORE CLI import; alias imports inherit guards.
Guard installation and any attempted entry are fsynced to process events. No
prohibited entry event. Completed children report all6 counters0. Hard-killed
writer cannot run atexit/final audit; its installed-guards/calculate/pause events
were persisted before acknowledgement, not a manufactured final counter file.
Actual calculate/publication entry points observed independently of stored counts.
Recovery child's calculate guard would count and reject any invocation; observed0.
Existing transport regressions use offline/fake transports/metadata, not live calls.
No host-wide containment/monitoring or independent replay claim from these tests.

Normal draft/total/format/provenance/checkpoint; both real windows; active ownership
refusal; repeated idempotence; missing/corrupt/oversize payload/metadata/digest;
changed source/version/policy/processor/checkpoint context; mismatch/partial/extra/
missing-completed output; unknown/orphan/multiple task/accounting/schema; unapproved/
unresolved/computing/approved/revoked conflicts; failed-calculation no retry; denied
all operations before reads/state; explicit approval gate, later exact reuse,
expiry and tamper/revocation; CLI fixed-input/kind/preflight/path restrictions.

### Preservation / exact review set / limits

Starting snapshot207 files; excluding3 authorized existing editable files,
**204/204 protected hashes unchanged**. Original runtime inventories unchanged:
I1 36, I2 23, I3 14, I4 41 files; no additions/removals. Includes original approvals,
expiry, failures/fences, candidate evidence, I4 conflicting accounts and unresolved
ledger. Existing Decimal/permission/review/approval/reuse source unchanged; only
CLI integration/new service/tests/operator instructions. Old README preserved
exactly around new insertion; original approved contract is an exact byte prefix.
No Git operations performed, so no fresh commit/clean-tree claim manufactured.

Review files: NEW src/project_local/checkpoint.py;
tests/project_local/checkpoint_worker.py and test_checkpoint.py;
existing __main__.py and operator README; append-only contract mapping/checkpoint;
this new readiness report. Ignored preservation-before.json, preservation-final.json
and three pre-change file copies retain identities. Current SHA-256:

- checkpoint.py e26943332774cdd22a59cc43f280b8ee71a41924e29a8aa29fc7ec4d1ff3b22c
- __main__.py 6d00cb962b8123095d7ad66129f13d89ddfc5fbc63ab7cddcbb62d0808b5dec7
- checkpoint_worker.py 051fc7476aca097e225b1b0fd94c1f7744c1e8ed4b6b9235a7b5ed0c0614fa3e
- test_checkpoint.py 2ba36daccf0c9dab892105ab832dc87f49fe11fdd74745d87839dafba5d68229

Default owner store supplies-v1/state.sqlite3 remains absent: no actual owner
draft/approval created. Recovered test outputs are unapproved; explicit simulated
approval tests authorize nothing outside their disposable fixtures. Operator README
explains commands, block conditions and actual human-review/approval stop.

Qualification ONLY current Windows laptop/one task/cooperating commands/two declared
process windows. No distributed fencing, malicious metadata protection, general
stale-worker or noncooperating edits, service cancellation, arbitrary power-loss/
disk durability, broad recovery/restore, second-person reproduction or final system
qualification. A crash before checkpoint/during partial publication blocks rather
than recomputing/overwriting. Existing cooperative10s metadata/60s operations are
not hard OS I/O cancellation. Checksum is corruption/context validation, not a
signature against a trusted operator rewriting all metadata. No live AI/runtime
model metadata, dependencies/install/service/model changes or Git delivery.

## Closing shared ledger / exact next authorized action

Observed I&I interval13:46:31–14:10:57 Toronto =24m26s through final preservation
check. Conservatively charge26m INCLUDING final report/handoff tail (finish by
14:12:31 or charge excess). Plus MASTER3 = **29/120m charged, at most91m remain**,
less unrecorded human/other active effort. Fault-observation/tool waiting counts
within this continuous active interval; model waiting0. Checkpoint60 after31m
further shared work; initial evidence target90 met; hard120 unchanged. Verification,
repairs, coordination/reporting do not receive a new allowance. I4's unresolved
historical budget remains separate and unreconciled, not fabricated into I5.

STOP author implementation. Verification handoff: inspect all eight checks,
Windows kernel ownership lifecycle, fail-closed state validation, transaction and
publication ordering, actual child acknowledgements/kills/exit/acquisition, raw
body/metadata/publication/counter/idempotence evidence and204 preservation hashes.
Latest complete full suite155 PASS; test-only raw-capture/assertion enrichment
subsequently checked by2 real-child PASS. No independent validation claimed.
Any separately assigned rerun/fix must consume SAME remaining shared allowance.
Human acceptance and any real new-artifact quality approval remain explicit and
pending. No chats messaged, source staged/committed/pushed or wider scope released.
