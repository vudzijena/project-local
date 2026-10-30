> Current status supersession — 30 October 2026: the owner ACCEPTED Increment 2
> within its approved registered synthetic CSV scope after actual quality review,
> explicit approval/reuse and Verification's recommendation. Initial readiness,
> pending-owner and next-action statements below remain historical, not current
> execution permission. 106 tests were author-run; Verification did not rerun
> them or replay CLI observations. Original expiry 2026-10-31T15:23:04.327618Z
> is unchanged. No complete-system/final-architecture acceptance follows. See
> [acceptance](../../progress/README.md#increment-2-accepted-within-scope--30-october-2026),
> [reviewed evidence](reviewed-evidence.json) and [prepared inventory](sharing-manifest.json).
> Only authorized packaging follows; stop for human CONTENT REVIEW before Git work.

# Increment 2 readiness — 30 October 2026

Status: initial implementation ready for sequential Verification/owner gate,
NOT accepted. Direct human authority,
boundaries/checks and context-interruption correction are in the
[contract](../../docs/architecture/build-increment-2.md). Writer: Implementation
and Integration. MASTER coordinates sequential Verification; owner demo required.

Shared90-minute ledger:15m conservatively charged before resumption (I&I10m,
MASTER reserve5m; not precise stopwatch). Resume2026-10-30T02:25:32-04:00;75m
maximum remaining at that point. Close this running active interval at handoff;
carry cumulative charge/remaining to Verification/demo, no renewed allowance.
At45m report; stop90m. Unknown human/other-track time is not silently zero.

Earlier newly authored four I2 files were deleted because stale context revived
the old I1 walkthrough. MASTER confirmed no superseding human instruction and
resolved resumption. These are recreated records/fixtures, not recovered history.
No earlier I2 code/tests completed; no existing evidence or state was edited.
Read-only Git status clean at HEAD54024cb2dcd664a2a4b341ceb93c418eb2db1440.
Protected tracked files and known I1 fictional runtime/evidence byte hashes were
snapshotted read-only before code changes; final comparison pending.

No live application AI/model/runtime metadata calls; no installs or Git mutations.
No host-wide containment, independent reproduction, final architecture or platform
credit/spending enforcement claim. Deterministic test approvals will be SIMULATED.

## Implement -> test -> inspect/fix -> retest (actual author checks)

- Added registered CSV task in src/project_local/csv_totals.py, small CLI dispatch
  integration and README owner instructions. Uses existing App permission,
  review/approve/repeat/revoke methods with overridden CSV context/artifact path.
  Separate NEW I2 requests + totals_runs schema, version2; existing wrong schema
  is blocked without migration. Existing I1 App/client/transport/lifecycle and
  global model defaults are byte-unchanged. No model fields in CSV provenance.
- Input fully validates before totals processor dispatch. Decimal precision80
  supports bounded numeric lengths/rows without float or rounding. Calculation
  attempt committed before processing; failure remains unresolved, no retry.
  Generated hash and approved hash are separately labeled. Draft edits require
  fresh hash review; approving human edits does not recalculate/certify arithmetic.
- First targeted run: `python -B -m unittest discover -s tests/project_local -p
  test_csv_totals.py -v`:17 tests passed in1.540s. First full run:
  `python -B -m unittest discover -s tests/project_local -v`:104 passed in13.000s
  (87 unchanged I1 regressions +17 new). No executed test failure occurred.
- Source review then found falsey-default handling could accept explicit empty
  kind/input values. Fixed defaults to apply only to None; added empty-input
  negative assertions, deadline/size and edited-draft exact-review checks. This
  was an inspection-found defect, not a fabricated failed-test observation.
- Targeted retest:19 passed in1.491s. Final full retest:
  `python -B -m unittest discover -s tests/project_local -q`:
  **106 passed in6.980s** (87 existing +19 new). All below60s per suite operation.
- Executed actual module `python -B -m src.project_local --help`; task/input
  selectors and existing lifecycle displayed. Positive CLI tests call actual
  main/parser/dispatch with an internal disposable constructor factory, not an
  operator path override. Separate CLI processes in the owner demo remain pending.
- `git diff --check` passed. Ignore check: only .local preservation data excluded;
  new source/tests/fixtures/report eligible. No ignore/attributes edits.

## Observations, instrumentation and preservation

19 new tests cover exact bytes/totals, registered fixture hashes/LF, no automatic
approval, all-route denied identities before protected reads, unknown/empty kind
or input, schema/row/numeric/finite/integral/nonnegative/cent notation validation,
formula-like item/value rejection, malformed registered input, source size,
row count, output size, deadline, Decimal precision, exact confirmation/hashes/
future aware expiry, persisted approval, identical-byte repeat, edited-draft
review, source bytes/versions, processor/policy, expiry/revocation/tampering,
unresolved no-retry and wrong-schema/missing-state protection.

Six process-scoped traps in EVERY new test, each asserted call_count0:
CLI preflight, OllamaClient constructor, SubstituteClient constructor,
ollama.exchange, http.client.HTTPConnection, socket.create_connection. A wrapped
actual calculate function independently measures calculation dispatch. Valid
draft observed calculations1, model dispatches/responses0/0. Approved repeat
after reopen observed identical UTF-8 bytes and unchanged calculations1 with
zero additional actual calculation calls; expiry/revocation add zero reads;
denied/unknown/malformed dispatch zero calculation as applicable. Existing live
regression routes use mocked transports, not live runtime calls. This is not
host-wide monitoring, effective runtime qualification or independent validation.
ALL test approvals SIMULATED in disposable I2 stores cleaned by tests.

Canonical unedited output SHA-256:
`131c0ea08b0a6140c72345519afb21e4ae9800451c44f38566378ec433fe700e`.
Source supplies-v1: `0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c`.
Malformed-v1: `e505c67dd43238a394e42cd17c2e94b67505c02a9f97dc521edbcbfdf49efedb`.

Read-only pre-change snapshot110 files; final comparison108/108 protected files
unchanged, only authorized existing CLI/README changed. Includes36 existing I1
runtime files (no additions/removals),25 candidate paths, original fixture,
real/simulated approval/state/expiry, failures/fences. README original normalized
text remains an exact suffix after new instructions. No candidate code executed.
Before-map and comparison retained ONLY in ignored I2 runtime:
preservation-before.json, preservation-check.json. Scope is selected tracked/
known I1 fictional runtime/evidence files, not every unrelated host file.
Owner `.local/project-local/increment-2/state.sqlite3` absent at final check:
no owner output or approval was created. No original evidence overwritten.

## Exact review set and limitations

Eight assigned files: existing src/project_local/__main__.py and README.md;
new src/project_local/csv_totals.py; tests/project_local/test_csv_totals.py;
fixtures/synthetic/increment-2/supplies-v1.csv and malformed-v1.csv;
docs/architecture/build-increment-2.md; this readiness report. No other tracked
changes. Source identities at handoff (SHA-256):

- CLI: eda8d72ddea44cd390b5e560584043a1ae450e4ab392b5feeafd951b4270b6ef
- CSV: e9c4edd33582ea1eb5cca2445962f5bf0fe7b494b85492e0faa79c58ac54509c
- Tests: cd07e3f6cfba512d98a1fd51c5c20433dc82fbaf8c7017e0cf2f76b7e7b5400f

Trusted local operator/SQLite are not tamper-proof authentication/storage.
Cooperative DB/calculation deadlines and bounded reads do not interrupt blocked
OS disk operations. No concurrency/recovery/host-wide security/economics claim.
No new dependencies, install/runtime changes, live model/metadata calls,
stage/commit/push, or independent Verification occurred. No full-system acceptance.

## Shared budget checkpoint and exact next action

Resumption observed02:25:32 through02:36:11 Toronto =10m39s at last preservation
check. Charge conservative12m for this resumption including report/final handoff
tail (stop by02:37:32; if exceeded, charge excess). Added to MASTER's15m prior
charge = **27m cumulative used, at most63m remaining of original90**. This is a
conservative budget charge, not invented exact effort. Model waiting0. Other
unrecorded owner/reviewer effort remains unknown, must be charged before further
work. Cumulative45m report still due after18m additional shared active work;
hard90m stop unchanged. No separate allowance for Verification/demo/fixes.

STOP initial implementation. MASTER assigns sequential Verification under remaining
shared time, then coordinates owner demo. Actual one-at-a-time commands/expected
outputs are in source README. Start with denied bob, malformed input, valid alice
request; review actual returned ID/source/CSV/hash and status. WAIT for explicit
owner quality review/exact-artifact approval before recording approval; then
check persisted identical reuse/counters. Tests cannot grant owner approval.
No further implementation or acceptance claimed by this handoff.

## Owner demonstration, first half — 30 October 2026

Authority: MASTER's current follow-up after sequential Verification (turn
01a18b88-3e8c-7892-a937-337985b95175). Verification reported independently
recomputed108 protected hashes and source/test/fixture identities, no blocker;
did not rerun tests. Author106 retained; this demonstration runs no new tests or
code changes. MASTER carried shared charge32m (I&I27 + Verification3 +
coordination2), at most58 remaining before this interval. Owner has NOT yet
reviewed/approved this new output. This supersedes the earlier absent-owner-state
observation only: new state is intentionally created by this authorized demo.

Started02:41:01 Toronto. Confirmed owner database/evidence absent, only existing
preservation files present. Seven literal `python -B -m src.project_local ...`
CLI invocations executed in separate subprocesses from repository root, each60s
parent timeout. Temporary sitecustomize instrumentation was supplied through
ONLY each child's PYTHONPATH (root + temporary directory); no app/system/site
installation or source edit. Temporary instrumentation directory cleaned.
Imported class/function definitions do not initialize a model. Before CLI import,
six entry points were trapped: ollama.preflight/OllamaClient/exchange,
client.SubstituteClient, HTTPConnection, socket.create_connection. A wrapped
actual calculate and CsvApp.read measured processor/protected reads per child.
This does not monitor unrelated host processes. Parent preservation/metadata/
artifact reads are outside child counters, not concealed by a zero-read claim.

Actual commands share prefix python -B -m src.project_local:

| Arguments | Exit/status | Actual calculation calls | Protected reads |
|---|---|---:|---:|
| --actor bob --task csv-totals request | 2/blocked: denied fictional profile | 0 | 0 |
| --actor alice --task csv-totals --input malformed-v1 request | 2/blocked: values must be finite | 0 | 1 |
| --actor alice --task csv-totals --input supplies-v1 request | 0/draft, approved false | 1 | 1 |
| --actor alice --task csv-totals review cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9 | 0/draft | 0 | 2 |
| --actor alice --task csv-totals status cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9 | 0/draft | 0 | 0 |
| --actor alice --task csv-totals repeat cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9 | 2/blocked: explicit approval required, no regeneration | 0 | 0 |
| --actor alice --task csv-totals status cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9 | 0/draft, unchanged | 0 | 0 |

Every one of six AI/network/client-initialization trap counts was0 in EVERY
child. Bob created no database. After malformed rejection SQLite had0 requests,
0 calculation attempts. Valid draft persisted calculations1, dispatches0,
responses0, usage NOT_APPLICABLE, waiting0, error null, approval null. Reopening
in later processes preserved draft. Before/after blocked repeat status identical.

Request ID: `cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9`. SYNTHETIC input, actual
ordinary Decimal output, NOT simulated AI. Exact source UTF-8/LF/final LF:

```csv
item,quantity,unit_price
notebooks,3,4.50
pens,10,1.20
folders,2,3.00
```

Exact draft UTF-8/LF/final LF:

```csv
item,quantity,unit_price,line_total
notebooks,3,4.50,13.50
pens,10,1.20,12.00
folders,2,3.00,6.00
TOTAL,,,31.50
```

Source SHA-256 `0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c`.
Draft SHA-256 `131c0ea08b0a6140c72345519afb21e4ae9800451c44f38566378ec433fe700e`.
Direct artifact bytes matched returned review text and this hash; generated and
review hashes identical, approved hash null. Provenance: actor alice, scope
alice-only, purpose csv-totals-review, task csv-totals, input supplies-v1,
source_version SYNTHETIC-SUPPLIES-V1, policy fictional-alice-csv-only-v1,
processor decimal-csv-totals-v1, artifact_version1, format csv, arithmetic Decimal,
processing_route ordinary-python-decimal, source hash above; no model/settings.

Ignored runtime evidence: owner-demo-initial.json (bounded full command outputs/
exact source/draft/provenance/status/byte representation), owner-demo-audit-0.json
through -6.json, owner-demo-preservation.json. Preserved historical report sections.
Final comparison108/108 protected hashes unchanged; CLI/CSV/test handoff identities
also unchanged. No old I1 state/approval/expiry, candidate or fence changed.

Conservative demonstration/report budget charge5m, including final handoff tail,
from02:41:01; stop by02:46:01 or charge excess. **Shared cumulative37m used,
at most53m remaining** (32 carried +5). This is a conservative charge, not precise
stopwatch accounting. Model waiting0. At45m checkpoint after8m further shared
active work; hard90m unchanged. Owner/other activity not measured here is not zero.

STOP for MASTER to DISPLAY actual source/draft/hashes for human quality review.
No approve/revoke/acceptance call made. No approval granted by demonstration or
prior SIMULATED test approvals. Actual new owner instruction must identify exact
artifact and future expiry before any approval can be recorded. No live AI or Git
operation authorized. Ready for owner review, NOT accepted.

## Actual owner approval and reopened reuse — 30 October 2026

Authority/source: new direct owner instruction in MASTER, relayed to this chat:
"I approve the exact Increment 2 CSV draft presented for request
cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9, with grand total31.50." Owner assigned
hash verification, recording approval with24-hour expiry, close/reopen identical
reuse with zero recalculation/AI, then sequential Verification recommendation.
This is ACTUAL OWNER approval of the reviewed fictional CSV, distinct from all
prior SIMULATED test approvals. It is not final Increment 2 acceptance.

Started2026-10-30T11:20:54.8067537-04:00 Toronto (15:20:54 UTC). Carried shared
budget39m (prior37 + MASTER coordination reserve2), at most51m remaining, less
unrecorded human/other active effort. Meeting/idle gap was not charged as work.
Current contract/readiness and approval/reuse implementation were reread narrowly;
no research, code/test changes or Git command (including status/diff) occurred.

Both reviewed source/artifact hashes checked directly BEFORE approval; matched:

- Source: `0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c`.
- Artifact: `131c0ea08b0a6140c72345519afb21e4ae9800451c44f38566378ec433fe700e`.

State initially draft/approval null. CLI status/review confirmed same hashes and
exact previously displayed bytes. Hashes rechecked immediately before approval
and again after reuse; any mismatch would have stopped without approval. Existing
approval mechanism also reread/validated both hashes/context/confirmation itself.

Recording timestamp from REAL UTC clock immediately before launching approval:
`2026-10-30T15:23:04.327618+00:00`.
Stored approved_at exactly that value. Stored expiry:
`2026-10-31T15:23:04.327618+00:00`.
SQLite reopened read-only confirmed difference EXACTLY24 hours.
Toronto:30 October11:23:04.327618 EDT through31 October11:23:04.327618 EDT.
Approval subprocess actual wall bounds15:23:04.328790–15:23:06.035811 UTC.

Timing method/limit: process-scoped instrumentation passed that freshly captured
UTC snapshot through CsvApp's EXISTING injectable clock for the approval child
ONLY, so approved_at and CLI --expires share the same real recording timestamp
without a microsecond discrepancy. No OS clock change, future/past fabricated
clock, app source edit, direct approval SQL write or post-hoc expiry adjustment.
Snapshot precedes process/commit by milliseconds/seconds (wall bounds above), not
a claimed exact physical commit instant. All subsequent processes used the normal
real clock. This approval timing is explicit author instrumentation, not a claim
that uninstrumented CLI automatically chooses a24-hour duration.

Eight separate actual module CLI processes from root, all exit0, each60s parent
bound. Prefix python -B -m src.project_local --actor alice --task csv-totals:

| Operation | PID | Result | Calculation guard calls | Protected reads |
|---|---:|---|---:|---:|
| status ID | 11532 | draft,1/0/0 | 0 | 0 |
| review ID | 17804 | reviewed source/artifact hashes match | 0 | 2 |
| approve ID, exact arguments below | 36712 | approved | 0 | 2 |
| status ID, reopened | 32284 | approved,1/0/0 | 0 | 0 |
| review ID, reopened | 18420 | approved, identical bytes/hashes | 0 | 2 |
| repeat ID | 18328 | reused, identical approved bytes | 0 | 2 |
| --input supplies-v1 request | 26404 | reused, identical approved bytes | 0 | 2 |
| status ID | 29920 | approved,1/0/0 unchanged | 0 | 0 |

Here1/0/0 = persisted calculations/model dispatches/responses. ID in every command
is cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9. Exact approval suffix:

```text
approve cbbe5dfc-2e0f-4da3-aba3-a8bffcf098e9 --source-sha256 0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c --artifact-sha256 131c0ea08b0a6140c72345519afb21e4ae9800451c44f38566378ec433fe700e --expires 2026-10-31T15:23:04.327618+00:00 --confirm "I reviewed and approve these exact bytes"
```

Every subprocess fully exited (communicate returned) before the next launch;
unique PIDs demonstrate distinct processes/reopening. Approval committed via the
existing App.approve, then independent read-only SQLite open observed persistence.
Both reuse outputs were UTF-8 encoded and compared byte-for-byte to preapproved
file bytes and SHA-256; identical. Final approved metadata/status unchanged after
reuse; calculations1, dispatches0, responses0, usage NOT_APPLICABLE, waiting0,
error null. Approved hash equals generated/review/current artifact hash. Exact
source/draft/provenance are preserved in the preceding demonstration section.

Each child had the same six process-scoped AI/network traps as the first demo;
ALL counts0. Actual task.calculate entrypoint replaced with counting fail-fast
guard: would record and reject any recalculation; count0 in EVERY child. Protected
read wrapper delegates normal read and observes only child reads above. These
observations go beyond persisted counters but do not monitor unrelated processes.
Temporary sitecustomize via ONLY child PYTHONPATH; temporary directory cleaned,
no system hook installed. Parent hash/SQLite/preservation reads are outside child
instrumentation, not claimed absent. No model preflight/client initialization,
generation, install/service/config change, application code change or test run.

Bounded raw fictional facts retained only in ignored I2 runtime:
owner-approval-reuse.json, owner-approval-audit-0.json through -7.json,
owner-approval-preservation.json. Files created exclusively; earlier captures/
readiness sections retained. Preservation check108/108 protected files unchanged;
CLI/CSV/test identities unchanged. Existing I1 source/real approval/state/expiry,
candidate evidence and consumed fences untouched. No I1 approval renewed, even
though its historical expiry may now have elapsed.

Budget: charge conservative5m for this11:20:54–handoff interval including report
tail; stop by11:25:54 or charge excess. Shared **44m used, at most46m remaining**
(39 carried +5); NOT a precise stopwatch or renewed allowance. Model waiting0;
unrecorded human/other effort remains unknown.45m progress checkpoint is now due
after ONE additional shared active minute; report immediately when reached.
Original90m hard stop unchanged. Later Verification/reporting counts in same pot.

STOP for MASTER's sequential Verification recommendation and owner acceptance
decision. Approval/reuse demonstrated by author; no independent rerun or final
Increment 2/full-system acceptance declared. No chat messages or Git operations.
