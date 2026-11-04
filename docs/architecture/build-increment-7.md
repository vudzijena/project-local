# Increment 7: approved CSV procedure reuse — 3 November 2026

Direct owner approval in MASTER adopts Design and Research proposal turn
`01a1a417-ff13-75a2-8415-34f966f8f624`. Use owner-supplied delivered baseline
`8f00163761dcf0913aa5ac80e2bc1470cd3ff05b`; no Git verification in MASTER.
This advances R2/R10 by applying one reviewed procedure to another input without
transferring approval of any output. Implementation and Integration owns detailed
work; Verification reviews separately and the owner decides acceptance.

## Scope and decision order

One fixed CSV procedure, two registered synthetic inputs, existing desktop workflow
and unchanged Decimal calculation and validation. Add one valid synthetic fixture
with distinct expected totals and only the minimum selection/status UI. Use isolated
I7 state. Preserve existing stores, approvals, expiries, fixtures and evidence.
No workflow editor, arbitrary uploads, new task types, recovery changes or autonomous loop.

Procedure approval is a separate explicit human decision bound to the reviewed
procedure identity/revision, policy version, named actor/scope, purpose, both
registered inputs, validity period and revocation status. Result approval separately
binds exact output bytes to one input and execution context with its own expiry.
Neither procedure approval nor approval of the first CSV approves the second result.

Check permission before protected reads, then eligible exact-result reuse, then
procedure eligibility before new calculation. Ineligible prior results block rather
than triggering replacement work. Procedure invalidation blocks new execution
without rewriting result approvals; reuse still requires valid result approval and
current context checks.

## Five approved acceptance checks

1. Without valid procedure approval, a permitted request for the second input blocks before calculation. Denied actors are blocked before protected reads.
2. With procedure approval, apply the same reviewed processor to the second registered input, check its distinct expected totals, and record input and procedure provenance.
3. The new draft remains unapproved. Repeating it before result approval blocks without recalculation. After explicit approval, repeating returns identical bytes with zero additional calculations.
4. Expired, revoked or mismatched procedure approval blocks new execution. It does not silently rewrite existing result approvals; result reuse still requires its own valid approval and current context checks.
5. The window distinguishes procedure approved, result awaiting review, result approved/reused, and blocked. Check affected regressions and preservation hashes. Label simulated approvals separately from the owner walkthrough.

## Handoff, budget and stops

Implementation and Integration: record baseline identities, fixed procedure and
input mapping before dependent work. Scope detailed edits to minimal integration in
`src/project_local/`, relevant `tests/project_local/` checks, one new synthetic fixture
under `fixtures/synthetic/`, and `evidence/increment-7/readiness.md`. Keep new state
and raw captures in ignored `.local/project-local/increment-7/`. Do not alter prior
evidence or approved processor/validation logic. MASTER retains status and decisions.

120 shared active minutes including implementation, tests, fixes, Verification,
owner walkthrough and reporting. Checkpoint 60; initial evidence target 90; hard
stop 120. Conservative MASTER charges: 3 minutes recorded for the interrupted
attempt, plus 2 for resumed review and verification. Total 5/120; at most 115
remain, less unrecorded effort. These are budget charges, not stopwatch timings.
No allowance reset per phase. Zero live AI, model metadata or external calls.

Stop at completion or the cap, or earlier if the existing processor cannot be reused
unchanged, accepted stores would need migration, a new dependency is required,
preservation fails, or approval semantics are ambiguous. Preserve failures; no
automatic extension. I4 stays closed with limitations; independent human reproduction
remains unmet and broader recovery unresolved. No implementation, chat dispatch or
Git operations in this MASTER recording step. No artifact approval or delivery release.
