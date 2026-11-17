# AnythingLLM integration 1 — offline milestone / Verification handoff

12 November 2026. Implementation and Integration. Owner selected AnythingLLM and
released this8-shared-active-hour package; contract was written first, then code
and fake tests continued without another routine permission round. This is new
maintained Development work, not reopening Candidate A or extending I13. Existing
I13 accepted/delivered baseline is owner-reported ed3197cc91733478db1d8f368690310be7d00805;
no Git/remote verification or operation was performed. I14/I15 remain paused.

**Working offline slice; installed frontend connection is pending runtime approval.**
The complete first runtime path and broad privacy/identity/quality gates are not
claimed passed. Stop here at a concrete runtime prerequisite after the independent
offline work is ready, well before the nominal120-minute checkpoint. No new hours,
phase reset or assumed independent/human acceptance.

## Milestones and observable behavior

| Milestone | Actual evidence | Remaining gate |
|---|---|---|
| M1 contract/source/config coverage | Contract, current governance/audit/targeted Discovery/Blue passages, pinned primary provider source, bounded nonsecret config discovery | Active installed version/provider/workspace/config remains UNKNOWN; no nonsecret deployment manifest found in inspected location |
| M2 maintained coordinator | New inputs register stable ID/revision/hash/scope/rubric; same workflow handles two new meetings; ordinary structured source needs zero AI; note extraction fake route, review/approval/restart/reuse/expiry/revocation/idempotency all checked | Semantic quote/question adequacy and missing-fact absence need human review; actual model/counter not qualified |
| M3 wire adapter | Pure Generic OpenAI-shaped JSON/SSE handler returns exact checked artifact, no tool calls or model postprocessing; denial/overrides/duplicates blocked | Actual AnythingLLM SDK/display/helpers/RAG/agent/provider/egress behavior unqualified; listener not activated |
| M4 early feasibility evidence | Fake vertical slice and preservation available below, actual effort accounted | Mandatory120-minute checkpoint still applies if package continues; runtime feasibility requires separately approved inspection/config plan |

The operator can register new synthetic meetings using the same module/control API,
then request `meeting planning revision 1` through the connector wire. Source ID/
revision are data, not dated module names; backend derives/persists normal intent
IDs. Control-plane intent-review exposes the exact ID/context for a separate one-
attempt admission. Frontend messages cannot approve workflows/results or grant
identity. Checked content is buffered until complete, source-grounded by exact
quotes and structurally validated, then returned verbatim as an UNAPPROVED draft.
Already-structured facts take ordinary checking/rendering, never an unnecessary
model call. This is one meeting workflow with two source formats, not general AI.

## Exact new paths / authority

- docs/architecture/skarva-anythingllm-integration-1.md — owner-bounded contract.
- src/project_local/meeting_coordinator.py — one SQLite authority for registration,
  scope, workflow approval, per-intent transport reservation, jobs/intents/events,
  checked artifact and separate exact-byte approval/history/expiry/revocation.
- src/project_local/anythingllm_bridge.py — pure POST /v1/chat/completions handler,
  exact registered-task grammar/JSON, trusted out-of-band synthetic principal,
  terminal denials, complete JSON/SSE content and measured SIMULATED boundary fields.
- src/project_local/meeting_control.py — maintained offline control CLI: register,
  workflow review/approve/revoke, intent-review, SIMULATED transport-authorize,
  result review/approve/revoke. Input files confined to Development/inbox, explicit
  synthetic attestation; no free-form upload endpoint, client or server startup.
- tests/project_local/test_anythingllm_integration.py — clean-parent, standard-library
  fake-wire tests; no Tk/display/Docker dependency or real socket/listener.
- evidence/realignment/anythingllm-integration-1/ — this handoff, source coverage,
  exact hashes, two SIMULATED wire examples and separately gated runtime proposal.

All new state/tests/baseline/diff/logs under
.local/project-local/skarva-development/anythingllm-integration-1/.
Default `state/` remains absent: imports/constructors do not initialize state.
No existing production/development frontend config, container or service changed.
No original source, historical guard/default, SQLite schema/store, approval expiry,
artifact, consumed fence or prior evidence was migrated/renewed/rewritten.

## State, approval and context boundaries

Permission precedes source/body/database access. Single synthetic principal alice
is a trusted-operator selector, NOT real user authentication. Frontend body actor/
approval/tool/provider fields are rejected; history has no authority and is not
forwarded to processing. Activation must separately bind a trusted local channel;
this handler cannot qualify a shared/hostile frontend or arbitrary local clients.

Registration attests synthetic non-confidential scope, strict UTF-8/text bound64KiB,
per-meeting question/unknown rubric and immutable revision identities. It cannot
detect falsely labelled confidential data; no confidential/multi-user use released.
The automatic validator proves required fields and source quotes/structured-source
values, not that a quote answers the question or a fact is truly absent. UNKNOWN
never invents missing owners/dates, but a human must confirm adequacy before approval.

Policy/model/digest/options/counter identity, source/rubric hashes, scope and revision
bind exact results. Result approval is separate from workflow and transport approval.
Every new extraction reserves durable intent and one-attempt admission before the
observed adapter boundary. A persisted in-flight/unresolved record never regenerates.
Writer contention blocks; this is SQLite serialization, not broad stale-worker or
model-process cancellation qualification. Deadline1200 is passed to injected fake
transport; default has NONE. Failure stays unapproved; no retries/fallback.

Approved reuse rechecks current source bytes/context/approval/expiry/artifact and
returns identical bytes with no counter/processor construction/call. Repeated
unapproved intent can return the same labelled draft idempotently; a new processing
intent cannot use it as approved work. Expired exact results can be inspected and
explicitly renewed against exact current hashes/future expiry; old approval is
retained in events. Revocation/context/source invalidation still blocks. No renewal
is automatic, and no test approval is a human/owner approval.

Unstructured input token admission counts the COMPLETE prompt under the identified
counter, adds768 output tokens +256 framing reserve and requires total<=4096.
Byte size alone never grants token admission. Missing/unqualified counter blocks
new work before source dispatch. All present counters/transports/authorizations
are SIMULATED. A real installed local counter/model transport remains a prerequisite;
no unavailable value is reported as measured tokens or effective runtime settings.

## Actual checks / failures and fixes

Supported clean fake entry point from repository root, existing Python3.11+ only:

```powershell
python -B -m unittest discover -s tests/project_local -p test_anythingllm_integration.py -v
```

Actual runs (overlap; do NOT sum them):28PASS2.882s;35PASS3.522s;
37PASS3.687s;40PASS4.549s; final42PASS4.650s. No unit-test failures occurred.
The final42 include permission-before-content, classification/UTF-8/byte bounds,
per-meeting registration, separate approvals, full-prompt token limits/unknowns,
expiry at dispatch, immutable source/rubric/artifact/context, restart/reuse, history-
preserving explicit renewal, revoked/superseded blocking, writer contention and
concurrent duplicate requests, incomplete/oversized/malformed/thinking-only/wrong-
model/missing fields, no retry, exact route/payload, SSE/JSON serialization, hostile
history/actor/tools/attachments and no dated per-input modules. No actual UI run.

Affected suite22PASS:17 existing I13 summary/release checks plus5 applicable
integration/CSV checks (both CSV totals/procedure/result separation). Harness in
Development/affected_checks.py temporarily relocates ONLY old tests' disposable
TESTS root to Development/fake-tests and restores it afterward. It does not edit
old tests or claim mocked locking as native qualification. One historical test
asserting original production state absent is deliberately excluded because the
accepted store now exists; that obsolete condition is not made true by deletion.
All other selected checks passed. This is not a full253-test/whole-system pass.
Affected real network guard counts:[0,0,0]; final fake suite guards sockets,
connection creation, DNS and unstubbed HTTP and asserts no real construction.

Retained final example:3 pure-handler actions for two notes, fake processing
boundaries[1,0,1],2 total fake POST /api/generate,0 GETs, byte-identical approved
reuse after reopening without exchange/counter. Its workflow/transport/result
approvals are AUTHOR SIMULATED values, explicitly NOT owner/human approvals.
No runtime SDK/frontend/HTTP/model request was performed. SSE fixtures do not
establish actual frontend postprocessing or retry behavior.

Non-test failures retained:
- Initial generated coordinator source had an escaped-newline SyntaxError; retained
  initial-syntax.txt, corrected literals before the first test run. No runtime call.
- Original DOCX console extraction hit a cp1252 output encoding error; targeted
  source reading repeated with ASCII-escaped output, original files not written.
- First diff generation read UTF-8 contract with host cp1252 and failed. Kept
  proposed-initial-partial.diff and diff-initial-error.txt; final uses explicit UTF-8.
- Two bounded source URLs were inaccessible; exact release/commit/file sources
  replaced them. No capability/absence claim inferred from failed retrieval.
No rejected synthetic failure case is presented as a real model/service failure.

## Measurement, preservation and release gates

Coordinator action timing runs explicit request through registration lookup,
admission/source checks, fake adapter/ordinary processing, validation and database
completion. Excludes frontend rendering/human review. Source-read counts and fake
counter values are author instrumentation; per-job dispatches are persisted adapter
boundary records, NOT confirmed server receipt after an interrupted reservation.
Test spies independently observe fake serialized routes. Server tokens/resources/
paid cost/effective settings/worker cessation are UNKNOWN. No general savings claim.
Frontend SDK metrics are not authoritative Skarva task/call/approval truth.

Baseline927 files rehashed:927 unchanged,0 missing/changed; includes736 prior
runtime files. Both I8 pins match. Existing accepted CSV/I13 code, defaults, stores,
approvals, expiries, raw evidence and consumed fences unchanged. New-source-only
patch + new contract, no Git. Exact hashes in source-identities.json; full baseline,
preservation.json and non-Git proposed.diff in Development root. Current original
DOCX identities are recorded for source traceability; their text was read via
read-only ZIP APIs, no claim of visual/comment audit or before/after DOCX hashing.
No candidate-a/storage/.env/runtimeDB contents were opened, copied or changed.

Actual installed nonsecret config coverage is LIMITED to historical docs and
bounded manifest discovery. No current active version/settings assumed. Source
research references pinned commit3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba, not a
qualified installed source. Agents/commands/RAG can run before Generic OpenAI;
provider choice alone cannot prevent bypass. No historical frontend modification.

**Smallest next runtime proposal:** runtime-proposal.md asks for at most2 read-only
Docker CLI inspections,10s/16KiB each, whitelisted image/state/port/mount-destination
fields only. No Env/host mount sources/full inspect/database/logs; no exec/start/
HTTP/listener/model calls. Generation ZERO. Proposal syntax checked, never run.
It does not authorize later activation. Current image identity, isolated Dev
configuration/no auto-downloads, trusted connector binding, disabled helpers/RAG/
agents/fallback/retries and a qualified local token counter must be reviewed before
actual end-to-end or generation. A new workspace in the old DB is NOT isolation.

## Effort and feasibility checkpoint

Author start09:55:25 Toronto12Nov; recording at2026-11-12T10:38:19.487153-05:00. Contiguous active
inspection/source review/contract/code/fixes/tests/evidence/reporting charged
44 minutes, including1-minute closing allowance. No passive model waiting.
Carry26 known minutes INSIDE480 -> **70/480 known shared active minutes PLUS
unresolved earlier MASTER intake/preparation**. I13's historical235m25 is not counted
again. Nominal410 minutes to hard cap, nominal50 to mandatory120-minute
checkpoint, each LESS unresolved effort; actual capacity/compliance not asserted.
This is an early working-milestone handoff, not a claim the two-hour gate passed.

Offline backbone appears feasible without new dependencies or rewriting historical
code. Credibility of the COMPLETE8h installed end-to-end path remains conditional
on the runtime/config/token-counter/bypass gates. Preserve roughly120 minutes for
separate checks/Verification/reporting; no permission to spend writing/rehearsal
reserve or silently add hours. The remaining known allowance must also cover all
owner/Verification/MASTER work and earlier unknowns. At120 cumulative stop/reassess,
or earlier if those unknowns threaten capacity/material scope changes emerge.

STOP now for separate Verification of this offline slice and an owner decision
on R1 runtime metadata inspection. There is no remaining routine offline code fix
identified; actual installed integration is blocked on that runtime prerequisite.
No independent validation, owner acceptance, live activation, Git delivery or
full-system completion is claimed. I4 closed limitations, I12 blocked reproduction,
full-state restore/broad cancellation/privacy/paid-admission qualifications remain
unmet; broader academic scope agreement stays pending.
