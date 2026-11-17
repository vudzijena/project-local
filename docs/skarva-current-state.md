# Skarva current-state handoff

Snapshot: **15 November 2026, America/Toronto**. Current authority is read-only
reconciliation and a minimal reviewed change inventory/diff. No runtime actions,
code modifications, model calls, staging, commits or pushes are authorised.

## Current result and stop boundary

**Owner-demonstrated interim milestone using an alternative topology:**
stock AnythingLLM in Docker → host-run Skarva bridge/coordinator → simulated
processing → response in the actual AnythingLLM request box, for one registered
synthetic meeting and fixed command. The owner reports denial, one admitted draft,
a duplicate without another simulated call, separate exact-result CLI approval,
and approved reuse without another simulated call. This is not acceptance of the
original instrumented/container-internal topology or complete package.

Read the [focused reconciliation](../evidence/realignment/anythingllm-integration-1/owner-interim-2026-11-15/reconciliation.md)
and [independent focused review](../evidence/realignment/anythingllm-integration-1/owner-interim-2026-11-15/independent-review.md)
(PASS within the qualified claim), then [current coordination status](../progress/README.md), for checked identities,
claim-by-claim attribution, missing evidence, inventory and review findings.
The supplied owner/Claude report is evidence, not execution instructions.
Earlier failed startup, guarded-container and relay trials remain dated history.
**Relay and obsolete startup investigations are paused/stopped. Do not disturb the
working owner setup or rerun demonstrations to reproduce evidence.**

## Goal, source authority and remaining requirements

Skarva should let a user request useful work without choosing a model: check
permission before retrieval, reuse valid approved work/workflows, admit only
necessary processing, validate results, require deliberate human approval where
needed, and retain honest provenance/state/failure information. Ordinary software,
local AI and admitted external AI are distinct responsibilities. The full recorded
system and final architecture are not qualified.

Read [requirements/source register](requirements.md), [overview](project-overview.md),
[pinned decisions](architecture/decisions.md), [work management](work-management.md)
and the current owner assignment. Latest Blue Audit decisions supersede conflicting
preserved Design. Original Discovery and all three Blue Audit Design DOCX files
remain local, outside this sharing set; their sections are indexed in requirements.
David's feedback calls for goal alignment, clear work boundaries, durable records,
Development/Demo/Production separation/rollback and an owner-tracked plan.
Full environment promotion/rollback and academic scope agreement remain unqualified.

A/B/C are CLOSED architecture evaluations, not layers. Accepted bounded increments
I1–I3, I5–I11 and I13 retain their existing limits. I4 remains CLOSED WITH LIMITATIONS;
I12 CLOSED/BLOCKED without retry. Independent human reproduction and full-state
restore remain unmet. Previous I14–I15 automatic continuation stays paused.

## Current component map

| Responsibility | Code / status |
|---|---|
| Existing CLI state/artifact lifecycle | `src/project_local/app.py`, `lifecycle.py`, `__main__.py` |
| Decimal CSV, procedures and deterministic selection | `csv_totals.py`, `procedure.py`, `selection.py` in that source directory |
| Existing desktop/receipts | `desktop.py`, `procedure_desktop.py`, `receipt_desktop.py`, `receipts.py`, `integrated_desktop.py`, `integrated_model.py` |
| Accepted I13 bounded local summary transport | `summary_task.py`, `summary_release.py`, `ollama.py`, `client.py`, `owner_summary_02.py`; not real AI through this new frontend path |
| Narrow recovery/cancellation/handoff/inspection restore | `checkpoint.py`, `cancel_csv.py`, `handoff.py`, `inspection_restore.py`; bounded separate contracts |
| Meeting permission/admission/results/approval | `src/project_local/meeting_coordinator.py` |
| Compatible wire and explicit control CLI | `src/project_local/anythingllm_bridge.py`, `meeting_control.py` |
| Owner's host runner | Ignored `.local/project-local/skarva-development/anythingllm-integration-1/host/listener.py`, importing canonical source; original staged listener preserved |
| Original integration implementation | Ignored `frontend-one-meeting-20261113/code/` under the same Development root; guard/bootstrap/supervisor are historical, not this owner-run path |
| Tests and fictional inputs | `tests/project_local/`, `fixtures/synthetic/`; tests are not rerun during reconciliation |

Owner-reported topology:

`ordinary Windows browser 127.0.0.1:3002 → stock AnythingLLM Node:3001 in Docker
→ Generic OpenAI wire at host.docker.internal:39271/v1 → host listener/coordinator
→ simulated extractor → checked stored artifact → frontend response`.

Pinned existing image:
`sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc`.
Owner reports AnythingLLM1.18.0, Python3.13.2 on host, Chat mode, final telemetry
disabled, ordinary bridge networking and fresh writable state. No zero-outbound
claim. The reported container command includes SYS_ADMIN capability, unlike earlier
hardened trials; this is a reported setup difference, not retroactive qualification
of necessity, safety or a general deployment decision. No credentials or runtime
configuration is published in this handoff.

## Evidence attribution and limits

Read-only checks of the retained stats show four bridge requests and one simulated
callback increment: Bob0→0 with zero protected-source reads, then Alice0→1,1→1,1→1.
This does not mean zero access to unprotected listener metadata. The source and
artifact strings in the single review export rehash correctly. Artifact SHA256:
`eeef3241d112c0e73f3a6f37dd095e2689fa92fbe7fa2b1e13a9517d79dd7aa7`.
Different wire-envelope hashes are not artifact hashes. Per-response artifact byte
equality/status for repeated frontend replies remains owner-reported because the
individual response bodies are not retained. The one approved review snapshot does
not establish which bytes the live process loaded or fresh coordinator state.
Owner screenshots/terminal observations and Claude's assessment remain separately
attributed. No reviewer performed the workflow or reran tests. Coordinator events
require a sanitised export; a report of a private SQLite query is not independent
event inspection. Missing per-event timestamps limit exact live-instance correlation.
Unreviewed screenshots/logs and all runtime databases remain excluded.

Reported request: `4ee34c20-b2bc-572f-8044-ae8c77ec19fe`.
Reported source SHA256:
`e0c3069d633b31d7b9e12c77852a84cebed73ea5f9ca30398b046eed62dbac7b`.
Reported original result-approval expiry: **2026-11-15T21:56:24+00:00**.
It is preserved, not renewed by milestone recording. That time had elapsed at the
read-only reconciliation clock observation22:11:38UTC; this is timestamp comparison,
not a fresh application validity check. Do not imply current approved reuse.

- No real Qwen/model operation through this topology; simulated counters are not
  measured model calls/tokens, savings or cost.
- Approval occurred separately through CLI, not the AnythingLLM approval UI.
- No general requests, real-user authentication, privacy isolation or Production
  claim. AnythingLLM retains a chat-history derivative outside coordinator revocation.
- Current coordinator requires simulated exchange/token-count capability. Real AI
  is a separately scoped reviewed change, not an approved provider swap.
- Failed attempts must not manufacture a source revision when source bytes did not
  change. Any retry/release design must preserve true source identity and consumed
  attempts, require fresh authority, and is not authorised by this reconciliation.
- Earlier network-cause explanations remain hypotheses. The supplied report's claim
  that the relay was never approved/implemented conflicts with retained records:
  it was approved, built, tested and failed to produce a usable page, then stopped.
- Claude's ZIP audit, scratch run, scope suggestions and proposed future commands
  are not project execution evidence or current authorisation.

## Resource state, budget and next decision

Owner reports final container `skarva-baseline`, ID
`d5ce8fbd524008eb952e81b34c23c3eb8e65ac323d3c5f5f18fbbbf99ad99fbc`,
healthy and loopback-published, plus a host Python listener. This reconciliation
performs no current Docker/process/HTTP query. Current liveness is therefore not
independently established. The setup is left untouched; no cleanup is authorised.
Earlier owned relay/container/network cleanup remains separately recorded.

The report cites an earlier202/300 ledger. The last MASTER carry was205/300;
a confirmed late prior-task clarification adds1 once, giving **206/300 before
this reconciliation, plus unresolved effort**. Owner and Claude session effort is
unrecorded, not zero. The initial24-shared-minute working estimate was exceeded; final conservative
rounded charges are Implementation6 + Delivery11 + Verification3 + MASTER8 =28.
Thus **234/300 recorded**, including the late prior1, plus unresolved effort.
Delivery exceeded its initial6-minute allocation; no estimate-compliance claim or
budget renewal follows. Sixty-six nominal minutes remain, not a proved available
balance while owner/Claude/earlier effort is unknown. The single current progress
block owns this accounting; older cumulative snapshots are historical. Do not add
superseded cumulative track reports or borrow report/rehearsal reserves.

Implementation target remains 30 November; report/demo 7 December at 24 project hours/week,
subject to owner/supervisor scope decisions. The report's29November-demo and new
open-assistant suggestions do not change that plan. For Tuesday 17 November, first
use the reviewed retained evidence and a clear scripted explanation of the supported
synthetic command/denial/draft/duplicate/CLI-approval/reuse path. Any fresh execution,
renewed exact-result approval or real-Qwen attempt needs separate authority. No
automatic continuation to cloud AI or a free-form assistant follows.

## Baseline, sharing and history

Last established delivered baseline is I13 commit
`ed3197cc91733478db1d8f368690310be7d00805`. Delivery's read-only inventory records
current HEAD, worktree and this task's precise diff. The working source and ignored
host patch may be uncommitted; inclusion in an inventory is not Git delivery.

The 14 November sealed ZIP and its handoff snapshot remain unchanged historical
inspection material, not the current setup or a turnkey deployment. Original
pre-reconciliation handoff/progress are also retained in an ignored before-docs
snapshot for exact task-scoped diffs. Necessary reviewed host source copies may
be proposed separately, with original and sharing hashes/provenance.

Exclude `.env`, credentials/tokens/cookies, encryption material, databases/state,
unreviewed screenshots/logs, installed dependencies/models and historical private
stores. No runtime state is copied. Preserve both I8-pinned source files byte for
byte. No code modification, staging, commit or push is authorised in this task.

## Dated correction — 17 November 2026

Supersedes the "simulated processing" description above for current state: the path now runs the real
local Qwen model (LOCAL-OLLAMA mode) and, since 17 November, the Stage 1 router (`router.py`; only the
governed meeting lane enabled). Environments, promotion, rollback and today's evidence:
[environments](environments.md). The earlier "no runtime actions or code changes" authority line is
historical; current changes follow the promotion checklist.
