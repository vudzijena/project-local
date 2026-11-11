## Current I13 sharing status - 11 November 2026

The owner accepted the bounded registered CSV/local meeting-summary workflow.
See [current status](../../progress/README.md) and [reviewed evidence](../../evidence/increment-13/reviewed-evidence.json).
Full-system qualification and David's academic agreement remain pending. I12 is
historical CLOSED/BLOCKED context with reproduction unmet. The semester plan is
the owner's working target. After delivery/closeout stop for supervisor feedback.
Earlier preparation/live-unreleased notes retain their dated context. Default
startup is live-disabled; consumed releases remain consumed. Historical host-bound
repository commands/locators are necessary frozen provenance, not portable launch
instructions or current execution authority. Another host needs separately reviewed
setup. Exact result expiry is unchanged. No I14 work follows from delivery.

# I13 integrated desktop — deterministic implementation, live UNRELEASED

The existing entry point now offers registered CSV totals and the fixed fictional
meeting summary. It does no work on launch/reopen/selection. I13 state is separate
under .local/project-local/increment-13; old stores and approvals are not imported.
The implementation currently enables NO real model metadata/generation. The
production desktop has live execution disabled by default; neither CSV procedure
approval nor a result approval enables generation. A future explicit owner live
release and a reviewed applicable authorization record/capability are both required.
No production authorization is supplied by the implementation/tests.

Future owner-reviewed entry point (do not infer execution/live release here):

```powershell
python -B -m src.project_local.receipt_desktop
```

Select csv-totals with supplies-v1/office-v1, or meeting-summary with the fixed
ALICE-MEETING-V1. No model choice or arbitrary input. CSV uses separate procedure
and exact-result approvals. Meeting requests need a separate live-attempt release;
new summaries stay unapproved until the owner reviews source, final draft,
provenance and the five fact groups, then deliberately approves exact hashes and
a future expiry. The facts are Maya/400 units; Leo/invitations/20 October2026;
venue undecided; booking responsibility unassigned; next meeting22 October2026.
Thinking is captured separately and is never a missing final answer's fallback.

Only one explicit summary request can be outstanding; controls lock while it runs.
Client timeout or closing HTTP cannot prove that the shared model worker stopped.
There is no automatic retry, token increase, service restart, fallback or recovery.
Any unresolved/ineligible prior result blocks replacement work. Approved current-
context reuse works offline without another client/preflight/model call. Task or
input changes clear pending confirmation and protected displays. Receipts grant
no authority: CSV AI calls remain unknown; summary counters measure application
POST invocation attempts, not model completion; all unavailable values remain
unknown. No general savings claim.

Author fake-only replay commands (isolated preparation-tests, SIMULATED approvals;
these are not a live release or an owner walkthrough):

```powershell
python -B -m unittest discover -s tests/project_local -p 'test_summary*.py' -v
python -B -m unittest discover -s tests/project_local -p 'test_integrated*.py' -v
```

Stop on failures and preserve captures. Verification and the owner review actual
evidence separately. I4 remains closed with limitations; I12 remains closed/blocked
without retry; independent reproduction, full-state restore and broader model-
worker cancellation remain unmet. Earlier operator notes below are historical
within their own increments and grant no new I13 execution authority.

---

# Increment 6 desktop owner walkthrough — awaiting review/acceptance

From PowerShell at `C:\Users\User\Project-Local`, run:

```powershell
python -B -m src.project_local.desktop
```

Existing Python/Tk only; no installation or AI. State is isolated at
`.local/project-local/increment-6/desktop`. Author tests use other disposable I6
paths and have not created this owner store. Profile selection is fictional,
trusted-operator convention, not authentication. This is supplies CSV only.

1. Launch: **Ready**, blank source/draft, no processing. Select Alice and click
   **Request totals**. Expect **Calculated**, draft/unapproved, calculations 1,
   model dispatches/responses 0. The established editable CSV is stored below the
   isolated state directory; the window itself displays read-only text.
2. Click **Review selected**. Inspect the registered source, line totals and
   **TOTAL,,,31.50**, both full SHA-256 values, and scroll through provenance.
   Record the selected task ID/hashes. Scope approval is not artifact approval.
3. Only if you personally decide to approve these exact reviewed bytes: check
   the attestation, manually type `I reviewed and approve these exact bytes`,
   provide a timezone-aware future ISO timestamp (or **Set expiry +24h**, which
   only fills a value), then click **Approve reviewed bytes**. Inspect approved
   status and saved expiry. Do not perform this step merely because author tests
   passed. Selection changes clear confirmation; review again before approval.
4. Close/reopen: expect Ready and no automatic action. Click **Load saved status**
   to inspect persisted status/expiry. **Repeat approved** should say Reused,
   display identical approved bytes/hash, calculations still 1, model counters 0.
5. When deliberately testing revocation of this disposable task, click **Revoke**;
   repeating must block without recalculation. Select Bob and request/load/review:
   denial must show no protected content. Switching profiles clears pending review.

Record observed results, any assistance and your actual approval decision/expiry
separately. Author automated approvals are **SIMULATED test approvals**, never
owner authority. Expiry/tamper/context-invalid blocking has deterministic author
coverage; do not edit accepted stores to reproduce it. Recovery controls and live
summaries are outside this window. Verification and owner acceptance remain open;
I4 remains CLOSED WITH LIMITATIONS / NOT PASSED. The actual author window was
checked on Windows/Python 3.13.2/Tk 8.6.15; other-platform reproduction and complete
accessibility qualification are not claimed.

---

Historical backend/operator instructions follow unchanged. They are not an I6
release of live generation or another increment's controls.

# Increment 3 accepted within scope — sharing note, 1 November 2026

The human owner accepted deterministic selection for the two registered goal/input
pairs, permission first and valid approved exact-result reuse before new work.
Earlier pending-Verification/owner-demo text below is historical. On 1 November
both original approvals are expired: I1 2026-10-30T14:00:03.220317Z and I2
2026-10-31T15:23:04.327618Z. Do not renew, bypass or clear state to repeat examples.
The owner's current demonstration reports blocking/clarification, not new native
positive work. New-CSV and no-prior-summary branches retain isolated-test evidence;
no new live summary is demonstrated or authorized. Original absolute cwd examples
mean an operator-selected checkout root; a clone has no historical runtime state.
See [current acceptance](../../progress/README.md#increment-3-accepted-within-scope--1-november-2026)
and [reviewed evidence](../../evidence/increment-3/reviewed-evidence.json).
Full system/final architecture remain unqualified. Only package preparation is
assigned; stop for human CONTENT REVIEW, without execution or Git delivery.

---

# Increment 5: isolated Windows CSV checkpoint recovery (pending review)

This new explicit mode does not alter accepted I1–I3 stores. I4 remains CLOSED
WITH LIMITATIONS / NOT PASSED; this is not independent human reproduction.
Use existing Python from repository root, current Windows laptop only. Fixed
supplies-v1 input, one task/store under `.local/project-local/increment-5/supplies-v1`.
No arbitrary path/model/processor selection or AI/runtime metadata calls.

```powershell
python -B -m src.project_local --actor alice --checkpoint-csv request
```

Normal result is draft/unapproved, line totals13.50/12.00/6.00,total31.50;
calculations1, model dispatches/responses0/0. Save ACTUAL returned task ID.
Repeated request does not recalculate an existing incomplete/unapproved task.
If a process was interrupted, only this explicit command attempts recovery:

```powershell
python -B -m src.project_local --actor alice --checkpoint-csv recover
```

After saved checkpoint/before publication: publishes saved EXACT bytes. After
publication/before completion recording: recognizes matching output and finalizes
same task without publishing again. Both return draft, approved false, calculations1.
Repeated recover is already_complete with same task/bytes and no new calculation,
publication or database change. No automatic startup recovery/retry. Inspect with:

```powershell
python -B -m src.project_local --actor alice --checkpoint-csv status <ACTUAL_ID>
python -B -m src.project_local --actor alice --checkpoint-csv review <ACTUAL_ID>
```

Review actual source, CSV, hashes and provenance. STOP for human quality review and
explicit approval; recovery never grants approval. Only after owner review/input:

```powershell
python -B -m src.project_local --actor alice --checkpoint-csv approve <ACTUAL_ID> --source-sha256 <REVIEWED_SOURCE_HASH> --artifact-sha256 <REVIEWED_ARTIFACT_HASH> --expires <FUTURE_TIME_WITH_TIMEZONE> --confirm "I reviewed and approve these exact bytes"
python -B -m src.project_local --actor alice --checkpoint-csv repeat <ACTUAL_ID>
```

Placeholders are NOT executable values. Test approvals are SIMULATED, never owner
approval of an actual artifact. Approval/reuse uses existing exact hashes/context/
expiry/permission checks. Approved/revoked tasks cannot be recovered/downgraded;
use normal reuse/review rules. One task only: no CLI reset/new-path command.

A Windows kernel byte-range lock spans preparation/publication/recovery (and
lifecycle operations). While writer active, another request/recovery is refused
before opening store/reading protected content. Do not remove lock files or infer
ownership from PID/age. A lock file remaining after exit is normal; kernel handle
ownership, not file existence, decides. Only cooperating commands in this copy
are covered, not distributed/noncooperating writes or general stale-worker fencing.

Missing/corrupt checkpoint, source/context drift, mismatched/partial output,
unknown/multiple/orphaned accounting or unsafe state BLOCKS without overwriting or
recalculation. Completed output missing also blocks; don't manually clear state to
force a retry. Preserve evidence and report blockers. Crash during calculation or
partial-file publication is outside the two declared recovery windows and blocks
safely; fsync/SQLite commit is not arbitrary power-loss or disk-durability proof.
Existing cooperative60s calculation/10s SQLite bounds are not OS interruption.

Author tests (isolated new I5 state, real isolated child termination, never services):

```powershell
python -B -m unittest discover -s tests/project_local -p test_checkpoint.py -v
python -B -m unittest discover -s tests/project_local -v
```

Fault hooks are private test callbacks, not production flags/environment controls.
[Contract](../../docs/architecture/build-increment-5.md) and
[author evidence](../../evidence/increment-5/readiness.md) distinguish actual child
tests, simulated invalid-state/approval fixtures, preservation and limits. Separate
Verification/human acceptance pending; no broad recovery/reproduction claim.

---

# Increment 2 accepted within scope — sharing annotation, 30 October 2026

The human owner ACCEPTED the registered synthetic CSV totals/review/approval/
exact-reuse scope. Earlier owner-gate statements and commands below retain their
historical learning context; they authorize no new run or approval. Interpret
original absolute checkout examples as the root of your own checkout. A clone
supplies source/evidence inspection, not the historical live state or approval.
Original approval expiry remains 2026-10-31T15:23:04.327618Z; no renewal or bypass.
See [current acceptance](../../progress/README.md#increment-2-accepted-within-scope--30-october-2026)
and [reviewed evidence](../../evidence/increment-2/reviewed-evidence.json).
The complete system/final architecture remain unqualified. Stop for human CONTENT
REVIEW of packaging; no tests, implementation, runtime calls or Git work is released.

---

# Increment 2 CSV totals — owner demonstration gate, 30 October 2026

The approved new capability uses ordinary Python Decimal arithmetic, not AI.
Implementation author checks do not accept this increment. Sequential Verification
and the owner's short demonstration remain required. Full scope/time ledger:
[Increment 2 contract](../../docs/architecture/build-increment-2.md) and
[readiness](../../evidence/increment-2/readiness.md). Increment 1 history below
remains intact; no old live commands are released by this section.

Run from `C:/Users/User/Project-Local` using existing Python. New CSV state is fixed
at `.local/project-local/increment-2/state.sqlite3`, with versioned `<ID>.v1.csv`
outputs alongside it. No arbitrary input/output/state path is accepted. There
is no model initialization, preflight or generation path in `--task csv-totals`;
that selector is mutually exclusive with summary substitute/live/release modes.
Trusted fictional alice only; this is not strong authentication.

Owner demonstration, one command at a time after Verification:

```powershell
python -B -m src.project_local --actor bob --task csv-totals request
python -B -m src.project_local --actor alice --task csv-totals --input malformed-v1 request
python -B -m src.project_local --actor alice --task csv-totals --input supplies-v1 request
```

First command: blocked, exit2, before opening state/protected reads. Second:
blocked for non-finite price before totals calculation; no request/artifact.
Third: new `draft`, `approved:false`, generated artifact SHA-256, task-specific
provenance, `calculations:1`, model `dispatches:0`, `responses:0`. No automatic
approval. Use its actual returned ID, not a fabricated/sample ID:

```powershell
python -B -m src.project_local --actor alice --task csv-totals review <ID>
python -B -m src.project_local --actor alice --task csv-totals status <ID>
```

Review displays the registered source, CSV draft and current source/artifact
hashes plus ordinary-python-decimal provenance. Check notebooks13.50, pens12.00,
folders6.00 and TOTAL31.50; exact input rows3*4.50,10*1.20,2*3.00. Output columns
are item,quantity,unit_price,line_total. Input source SHA-256 must be
`0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c`.
STOP for actual owner quality review and explicit exact-artifact approval.
No generated output has owner approval merely because tests simulated approval.

Only after that human instruction, using the actual reviewed hashes and chosen
future timezone-aware expiry (placeholders below are NOT executable values):

```powershell
python -B -m src.project_local --actor alice --task csv-totals approve <ID> --source-sha256 <REVIEWED_SOURCE_HASH> --artifact-sha256 <REVIEWED_ARTIFACT_HASH> --expires <FUTURE_ISO_WITH_TIMEZONE> --confirm "I reviewed and approve these exact bytes"
python -B -m src.project_local --actor alice --task csv-totals --input supplies-v1 request
python -B -m src.project_local --actor alice --task csv-totals status <ID>
```

Each command is a separate process. Approval must persist; repeat returns `reused`
and identical approved bytes. Recompute SHA-256 of returned UTF-8 text and compare
to reviewed/approved hash; calculations must stay1, model dispatches/responses0.
Author tests independently spy on the calculation function and trap AI/network
entry points; persisted counters alone are not host-wide call monitoring. Preserve
the owner's approved baseline; do negative mutation/revocation checks in disposable
test copies, not the owner store. Human active time counts within the SAME shared
90 minutes; coordinate with MASTER before the budget checkpoints.

CSV validation is deliberately bounded: exact header,1-1000 rows, safe item text,
finite nonnegative integral quantity, plain decimal nonnegative price with0-2
fractional digits, numeric fields<=32 characters, input/output<=64KiB. No float,
formulas, external imports or rounding. Source hashes are frozen; changed source
or processing context blocks without recalculation. CSV files are editable; review
again after draft edits and explicitly approve exact current bytes. Edits after
approval block reuse. Expiry/revocation/unapproved/unresolved work never falls
through to recalculation. Ordinary restart is not interrupted-work recovery.
Cooperative10s SQLite/60s calculation checks are not hard OS interruption.

Deterministic author checks (all approvals SIMULATED in disposable I2 state):

```powershell
python -B -m unittest discover -s tests/project_local -p test_csv_totals.py -v
python -B -m unittest discover -s tests/project_local -v
```

---

# Increment 1: accepted bounded implementation — sharing annotation, 29 October 2026

Increment 1 is human-ACCEPTED within its approved scope; the whole system and
final architecture are not qualified. A/B/C remain CLOSED. The preparation/no-live
text, original local working-directory examples and later release sections below
retain their historical context; they are superseded for current status by this
annotation and [acceptance report](../../evidence/build/increment-1/acceptance-2026-10-29.md).
The unchanged __init__.py no-live-transport docstring is also historical and does
not describe the later transport implementation. Python/test bytes are unchanged.

For portable reading, interpret original local cwd examples as the root of YOUR
checkout. All source paths are derived from __file__ or that repository root,
with working state under ignored .local/. The six named sharing evidence files
are inspection artifacts, not a copied state store, execution grant or turnkey
replay. The approved source fixture and copied output retain exact recorded bytes;
see [sharing manifest](../../evidence/build/increment-1/sharing-manifest.json).
Existing intent fences and historical approval are not recreated by a clone.
Original approval expiry remains 2026-10-30T14:00:03.220317Z, even after expiry.
Any reproduction needs future authority, fresh isolated state and human approval;
do not bypass expired/missing bindings or rerun historical live-release commands.
No tests, live calls, model download or service change is authorized by this README.

---

# Increment 1 walkthrough preparation

## Increment 3 goal selector (implementation, pending Verification/acceptance)

One exact-goal entry point checks permission and existing approved results before
selecting new processing. No model-based intent classification or automatic live
release is included. Existing commands below retain their original scope.
Only the two case-sensitive goal/input pairs shown below are accepted; missing,
empty, cross-goal, malformed-v1, ambiguous or unknown pairs require clarification
before protected reads. No request-kind, processor/model or path override.

```powershell
python -B -m src.project_local --actor alice --goal "total registered supplies CSV" --input supplies-v1 request
python -B -m src.project_local --actor alice --goal "summarize registered meeting" --input ALICE-MEETING-V1 request
```

These are usage examples, not a new live-call authorization. Existing I1/I2 stores
are read-only through this route. Eligible results return exact bytes; invalid,
expired, unapproved or unresolved prior results block without fallback. A summary
with no prior result returns `approval_required` and `selected_route=local-ai`,
without an active model client, preflight, network call or generation. The
historical accepted summary approval is not renewed or bypassed.

Only a CSV with no prior result executes the fixed Decimal processor, producing
an unapproved draft. Its new isolated state uses the unchanged CSV schema at
`.local/project-local/increment-3/csv/`. The earlier I2-child proposal was corrected
under the frozen contract; no accepted store is migrated or merged. New I3 work
is checked first, then accepted I2; an ineligible current record blocks rather
than falling through to older results. Nonempty stores missing metadata and
incomplete accounting also block. `malformed-v1` remains an I2 negative fixture,
not an additional selector input. No caller-selected paths are accepted.

For a new selector CSV ID use the same `--goal` with `review`, `status`, `approve`,
`repeat` or `revoke`, and omit `--input`. Approval requires the existing reviewed
hashes, explicit confirmation and future aware expiry. The selector refuses to
approve/revoke earlier accepted state. `request_work` reports new work for this
request separately from historical stored counters. Synthetic alice/bob selection
is a trusted operator convention, not strong identity authentication.

Read-only store adapters validate approved reuse before constructing the CSV
processor. A metadata-only Qwen2.5 descriptor is not an active model client.
New-summary approval-required identifies the fixed release and dispatches nothing.
`request_work` separates reuse, calculations, model initialization/dispatch/response
and runtime model-metadata calls. Local SQLite metadata lookups remain permitted.

Owner demonstration after Verification: run the two request examples one at a
time and inspect the returned decision reason/bytes. Existing valid I2 approval
may be reused; existing expired I1 approval MUST block rather than become a new
summary. No original approval is renewed. New-CSV/no-prior and simulated summary
reuse are covered with isolated I3 test stores; these are not new live AI evidence.
If a new CSV draft is created, inspect actual source/output/hashes using:

```powershell
python -B -m src.project_local --actor alice --goal "total registered supplies CSV" review <ACTUAL_ID>
python -B -m src.project_local --actor alice --goal "total registered supplies CSV" status <ACTUAL_ID>
```

STOP for actual owner review and explicit approval of those exact bytes before
any approve command. Tests use SIMULATED approvals only. No live summary step is
released, even if no prior summary exists. Missing old state is not reconstructed.

Author deterministic checks, using the existing Python with no installation:

```powershell
python -B -m unittest discover -s tests/project_local -p test_selection.py -v
python -B -m unittest discover -s tests/project_local -v
```

See [I3 readiness](../../evidence/increment-3/readiness.md) for actual checks,
conservative shared budget and handoff. No owner demo or acceptance is claimed
by author tests. No Git operation or AI/runtime metadata call is authorized.
Live summaries, broad routing, recovery and production qualification are excluded.

This is provisional implementation for the 25 October 2026 increment contract.
Python standard library only. The CLI has **no live model transport**. Its optional
substitute emits fixed fictional text and cannot establish model quality, effective
model settings, token usage, cost or live timeout behavior.

Run commands from `C:/Users/User/Project-Local` using the existing Python:

```powershell
python -B -m unittest discover -s tests/project_local -v
python -B -m src.project_local --help
python -B -m src.project_local --actor bob --substitute request
python -B -m src.project_local --actor alice --substitute request
```

The denied command exits 2 before opening state. The allowed substitute command
returns a draft ID without approval. These walkthrough commands are instructions;
the implementation task ran the test suite and help, not an owner approval flow
against the default working store. Test approvals are simulated in disposable
test stores and removed by test cleanup.

Use the returned ID in the following commands:

```powershell
python -B -m src.project_local --actor alice --substitute review <ID>
python -B -m src.project_local --actor alice --substitute status <ID>
```

Review prints the fictional source, editable draft and SHA-256 hashes. The file is
`.local/project-local/increment-1/<ID>.v1.md` relative to the repository root.
Editing a draft is allowed; run review again after edits. The source remains the
read-only meeting fixture. State is in the same ignored directory as
`state.sqlite3`. Repeating an unapproved request blocks rather than regenerating.

Only after personally reviewing the exact source and artifact, the trusted human
operator can choose to run:

```powershell
python -B -m src.project_local --actor alice --substitute approve <ID> --source-sha256 <REVIEWED_SOURCE_HASH> --artifact-sha256 <REVIEWED_ARTIFACT_HASH> --expires <FUTURE_ISO_TIMESTAMP_WITH_TIMEZONE> --confirm "I reviewed and approve these exact bytes"
python -B -m src.project_local --actor alice --substitute request
python -B -m src.project_local --actor alice --substitute status <ID>
python -B -m src.project_local --actor alice --substitute revoke <ID>
python -B -m src.project_local --actor alice --substitute repeat <ID>
```

Do not copy placeholders literally. The explicit confirmation is an operator
attestation, not proof that a person read the artifact. Synthetic alice/bob profile
selection is not strong authentication. The model never supplies authority.
Use `--substitute` consistently: it is part of processing provenance; a changed
client context blocks reuse. No new generation occurs on an ineligible repeat.

`app.py` checks permission, manages one SQLite store, binds approval context and
validates reusable bytes. `client.py` is the fixed substitute behind the small
`summarize(source)` interface. `__main__.py` supplies one CLI without caller-provided
source/output paths or request payload authority fields. No model output is run
as a command. Denied CLI requests do not open the metadata store.

The checks cover exact bytes, approval hashes/expiry, source and processing-version
changes, revoked approvals, denial before reads/dispatch, error counts and ordinary
restart. Restart changes in-flight status to unresolved; it does not restart work.
There is no recovery/worker-cessation guarantee or concurrent-worker support.

SQLite uses a ten-second busy timeout and a cooperative query deadline. File reads
are bounded to 64 KiB; the substitute duration is checked against 60 seconds after
return. These are not OS-level interruption guarantees for blocked disk operations
or a substitute that never returns. The executed suite completed below 60 seconds.
Live transport, its separate 20-minute bound, effective settings and actual worker
cessation remain outside this prepared substitute step. No live route can be
enabled with a CLI flag. Any future live implementation/release must retain the
contract's one-attempt/no-retry/manual-review boundaries.

SQLite and the filesystem are trusted local operator state, not tamper-proof
storage. Hash checks do not defend against an operator rewriting both metadata
and artifacts. No broad authentication, host-wide containment, automatic recovery,
isolated restore, second-person reproduction or savings claim follows.

The owner should walk through intake, denial, state and substitute tests before
deciding any next release. Live generation remains explicitly prohibited.

## Bounded live release — 26/27 October 2026

The owner's later explicit release supersedes the historical no-transport text
above for one attempt. `ollama.py` implements fixed loopback transport;
`run_live_release.py` is the one-attempt runner. Neither is selected by default.
The substitute walkthrough and its approval remain simulated evidence.

The runner checks the release-wide fence, snapshots the approved baseline
read-only, checks metadata, then uses fresh live-* state. Exclusive intent and
committed dispatch accounting precede one POST. It never retries, repairs or
approves output. Do not rerun it or remove the intent after success or ambiguity.

Live timeout is 20 minutes total with a 128 KiB response-body bound. The substitute
retains its 60-second check. Closing the client socket does not demonstrate that
the shared worker stopped. Requested settings and effective observations remain
distinct. See the dated readiness record for actual execution and limitations.

## Fixed offline real-result lifecycle — 29 October 2026

From `C:/Users/User/Project-Local`, the same CLI now reopens only the approved
known Qwen2.5 release context, without a generation client, metadata preflight or
new attempt claim. This flag accepts no model/state/intent override:

```powershell
python -B -m src.project_local --actor alice --release increment-1-qwen25-2026-10-29-01 review c997126d-c637-4049-94d5-a9020c9753e0
python -B -m src.project_local --actor alice --release increment-1-qwen25-2026-10-29-01 repeat c997126d-c637-4049-94d5-a9020c9753e0
python -B -m src.project_local --actor alice --release increment-1-qwen25-2026-10-29-01 status c997126d-c637-4049-94d5-a9020c9753e0
```

`review` returns source/draft/provenance and hashes. `repeat` requires valid exact
approval and returns the approved bytes; it cannot fall through to generation.
These read commands open existing SQLite in read-only mode with no schema setup
or in-flight restart update. Missing state, in-flight conflict, wrong/mixed model,
release, policy/version/settings or invalid approval context fails closed.
Unknown release, mode combinations and path overrides are rejected. The descriptor
has no summarize/claim methods. Synthetic profile selection is still trusted local
operator input, not strong authentication.

The REAL approval already exists and expires 30 October 2026 at
14:00:03.220317 UTC (10:00:03.220317 EDT Toronto). Do not reapprove, extend or revoke
it without a separate instruction. Approval/reuse commands do not imply final
Increment 1 acceptance. The example below describes the explicit approval syntax;
it was exercised only against disposable SYNTHETIC test state in this assignment:

```powershell
python -B -m src.project_local --actor alice --release increment-1-qwen25-2026-10-29-01 approve <SYNTHETIC_DRAFT_ID> --source-sha256 <EXACT_REVIEWED_SOURCE_HASH> --artifact-sha256 <EXACT_REVIEWED_ARTIFACT_HASH> --expires <FUTURE_ISO_TIMESTAMP_WITH_TIMEZONE> --confirm "I reviewed and approve these exact bytes"
```

Placeholders are not runnable values. Explicit approve opens only the existing
fixed state in read/write mode, performs the original checks and commits approval;
it does not create a database or alter in-flight rows. No automatic approval occurs.
The fixed offline context does not permit request, preflight or revoke commands.
Existing separately gated generation routes/defaults are unchanged; this lifecycle
flag grants no new generation authority. See readiness for actual checked results.
