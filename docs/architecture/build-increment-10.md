# Increment 10: directly owned CSV worker cancellation — approved 5 November 2026

Direct owner approval in MASTER adopts Design proposal
`01a1aca5-aea7-71b2-8775-d3d849086f20`. Delivered implementation baseline:
`d4ef07f58654bd1a8c13e3c6199f9c515ff3b0b5`. Account separately for the intentional
local I9 closeout in [progress](../../progress/README.md#increment-9-delivery-closeout--5-november-2026):
23/120 recorded, walkthrough effort unrecorded and step-by-step assistance disclosed.
Do not discard it or treat it as baseline content. MASTER performs no Git check.

Purpose: R9 controlled execution and R6 honest failure handling. Implementation
and Integration owns detailed work; Verification reviews separately and the owner
decides acceptance. No current result or artifact approval is implied.

## Scope and boundaries

One local command runs the existing registered supplies CSV procedure in one
directly owned child using new isolated I10 state. Ctrl+C requests cancellation.
Wait for confirmed worker exit before reporting stopped. Explain whether no result
exists, a prepared checkpoint needs explicit recovery, or publication completed.

Windows, one trusted operator and one directly owned worker only. No desktop
integration, AI cancellation, process trees, automatic retry/recovery, new task
types or autonomous loop. Preserve approval semantics: stopping neither approves
nor revokes output. Reuse the checkpoint schema without migration or new
dependencies. Publication cannot be promised rolled back; disclose completed effects.

## Seven approved acceptance checks

1. Normal execution returns the established 31.50 unapproved CSV.
2. Operator cancellation reaches an actual running child; record request, worker exit and elapsed stop time. Target confirmed exit within five seconds; otherwise report cancellation unconfirmed and block further work.
3. Use labelled test-only pauses before checkpoint persistence and after persistence/before publication. These test boundary handling, not realistic CSV duration.
4. After confirmed exit, no further worker writes occur. Writer exclusion stays effective until exit; explicit recovery alone may return eligible prepared bytes without recalculation or approval.
5. Test the completion race: disclose already-published output accurately, without overwrite, duplicate publication or automatic recovery.
6. Denied actors block before protected reads or worker launch. Repeated cancellation and cancellation without an active worker cause no effects.
7. Run affected regressions and preservation checks. Both I8-pinned sources remain byte-identical and the I8 lookup succeeds. Preserve all prior stores, artifacts, approvals, expiries and fences.

Distinguish author tests, independently performed Verification checks and owner
walkthrough evidence. Passing qualifies only this bounded cancellation route,
not general cancellation or full recovery. Test pauses are not production latency.

## Implementation handoff and assigned paths

Freeze source identities, worker ownership, checkpoint/publication boundaries and
stop-time measurement before dependent work. Minimal integration/operator notes
under `src/project_local/`, affected checks under `tests/project_local/`, and
author evidence at `evidence/increment-10/readiness.md`. New state, test pauses,
captures and preservation snapshots only under ignored `.local/project-local/increment-10/`.
Existing fixtures and historical state/evidence remain unchanged. No migrations
or changes to prior recovery/approval semantics. MASTER owns progress records.

Preserve `docs/architecture/decisions.md` SHA-256
`024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a`
and `evidence/increment-7/reviewed-evidence.json` SHA-256
`b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed`.
No append or repinning. Record I10 only in this contract, assigned progress and
new author evidence. I4 stays closed with limitations; independent human
reproduction and full-state restore remain unmet.

## Budget, calls and stops

120 shared active minutes including implementation, checks, fixes, Verification,
owner walkthrough and reporting. Checkpoint 60; initial evidence target 90;
hard stop 120. Conservative MASTER recording/verification charge 3 minutes;
at most 117 remain less unrecorded effort. Record assistance and walkthrough time;
no phase renewal or inference that unknown effort is zero.

Zero live AI, runtime model metadata or external service calls. Stop at completion
or cap, schema migration, dependency requirement, preservation mismatch, ambiguous
worker ownership/effects, inability to confirm termination or need to broaden
beyond one worker. Retain failures without weakening criteria. No implementation,
chat dispatch or Git operations in this MASTER recording step.
