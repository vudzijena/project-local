# Increment 6: CSV-only local desktop UI — approved 2 November 2026

## Authority, outcome and ownership

Direct human owner approval in MASTER adopts Design and Research's proposal,
chat `01a1668a-d156-7603-b699-14aae727fd80`, turn
`01a19dfa-dda2-7c50-9d18-9aa1e0e5b1ca`, including its eight acceptance checks
and scope boundaries. Purpose: advance R1 through a small local window for
request -> source/draft inspection -> explicit approval -> repeat/reuse -> revoke
of the existing offline supplies-CSV workflow. Show calculated/reused/blocked
outcomes, approval status and calculation/model counters. No new processing
capability or claim that a UI establishes independent reproduction.

MASTER records the contract and returns a handoff only; no implementation or Git
operations in MASTER. Implementation and Integration owns detailed implementation,
prerequisite checks, deterministic tests and author evidence under direct owner
assignment. Verification reviews separately; human owner performs the walkthrough
and decides acceptance. No actual artifact approval follows this scope approval.

Baseline reported by owner/Repository and Delivery:
`cf0bce69a32209e100d3fbe13fe96fc73af2350d`, accepted I5 plus I4 closure annex,
committed/pushed with matching local/live remote and clean tree reported. MASTER
has not freshly checked Git. I1–I3 and I5 remain accepted within scope; I4 remains
CLOSED WITH LIMITATIONS / NOT PASSED and independent human reproduction unmet.
A/B/C remain CLOSED; architecture and complete-system qualification remain open.

## Frozen scope and boundaries

- Registered supplies CSV only; existing Decimal processor/validation, total 31.50.
- Existing backend permission, approval, expiry, artifact and invalidation checks
  are authoritative. No competing UI policy or backend policy/semantic changes.
- New isolated I6 state; no accepted-store migration or modification. Preserve
  original approvals/expiries, expired records, artifacts, failures, fences and
  all historical evidence, including I4 conflicts and unresolved accounting.
- Native desktop interface, preferably the existing Python Tkinter if available.
  Check existing Tkinter/GUI prerequisites during implementation, not in MASTER.
  Missing prerequisites mean STOP: no installation, update or dependency fallback.
  Import success alone does not demonstrate the actual window walkthrough.
- Plain text/table display only: no HTML execution, arbitrary file upload, free-form
  assistant, model selector, network listener, external service or autonomous loop.
- No summary generation, new task type or new recovery controls. Leave I5's separate
  recovery workflow unchanged; broader recovery and reproduction remain unresolved.
- Synthetic profile selection is a trusted-operator convention, not authentication.
  Report usability/accessibility observations without comprehensive qualification.

## Eight approved acceptance checks

1. A fresh permitted request produces the established editable CSV and total
   31.50, initially unapproved.
2. Source, draft, provenance and hashes are inspectable before approval.
3. Approval requires a deliberate confirmation and valid future expiry, bound to
   the exact reviewed bytes. Changing the displayed selection invalidates any
   pending confirmation.
4. Repeat returns identical approved bytes with zero recalculation or model calls.
5. Revoked, expired, tampered or context-invalid results block without fallback.
6. Denied profiles receive no protected content; all actions enforce backend
   permission checks.
7. Closing/reopening preserves status without automatically processing anything.
8. Complete the actual window walkthrough, affected regressions and preservation
   checks. Distinguish author tests, Verification review and human acceptance.

## Detailed implementation handoff and allowed paths

Inputs: accepted backend code, contracts and reviewed evidence; existing supplies
fixture read-only; this frozen proposal/contract. Before dependent work, record
exact source identities, existing GUI availability, UI/backend call mapping and
isolated-state boundary. Stop on missing prerequisites or any need to change
backend policy, schema, acceptance or scope instead of silently redesigning.

Implementation and Integration is sole writer for minimal UI/integration and
operator instructions under `src/project_local/`, relevant deterministic checks
under `tests/project_local/`, and new author report
`evidence/increment-6/readiness.md`. New state, synthetic artifacts, captures and
preservation snapshots ONLY under ignored `.local/project-local/increment-6/`.
Append technical mapping/checkpoints to this contract without changing approved
scope/criteria/budget. MASTER retains status/decision ownership. Existing fixtures
stay unchanged; no prior stores, evidence/manifests, candidate files, ignore rules,
attributes or external workflow package edits.

Use adopted focused inspection -> minimal implementation -> test -> fix -> retest
instructions without executing/bootstrap of the external package. Keep short
explanations and actual owner walkthrough/review gates. Simulated test approvals
are not real owner approvals. Never automatically approve the owner's actual
draft: require review and explicit authorization bound to its exact bytes/expiry.
No installation, service/default change, staging, commit or push is released.

## Budget, calls and stopping conditions

New 120 SHARED ACTIVE minutes includes scope recording, implementation, checks,
fixes, Verification, owner walkthrough and reporting. Checkpoint at 60; initial
evidence target by 90; hard stop 120. Charge MASTER conservatively 3 minutes for
reading/recording/handoff, at most 117 remaining before detailed work, less
unrecorded human/other effort. Record intervals and conservative charges; no new
allowance per phase. Prior increment accounting remains separate, including I5's
reported final 57/120 and I4's unresolved ledger. No platform-credit cap asserted.

ZERO live AI and ZERO runtime model metadata calls. No model initialization,
preflight, generation or external fallback. Existing bounded backend operations
and local metadata-store limits remain; they do not establish hard OS cancellation.

Stop at completion or budget ceiling, missing GUI prerequisites, required dependency
or schema changes, altered backend semantics, preservation mismatch, sensitive
data or scope expansion. Preserve failures and assistance; no automatic extension
or weakened criteria. Return evidence for separate Verification/human acceptance.
UI success cannot reopen/pass I4 or establish broader recovery, independent human
reproduction, final architecture or complete-system qualification.

## Implementation mapping before code — 2 November 2026

I&I starts15:42:48 Toronto; MASTER3/120 carried, check60/target90/stop120. Existing
Python3.13.2/Tk8.6.15 tested by REAL Tk window560x150, mapped/viewable true,
event loop and normal close; no processing/state. Prerequisite passed, no install.
Read-only preservation map includes exact current backend/source/test/evidence/
fixtures and original I1–I5 runtime identities. No fresh Git baseline claim.

New desktop_model.py: thin backend adapter and immutable reviewed-hash token.
DesktopCsvApp only overrides existing allowed state root to I6; schema2 and ALL
CsvApp/App permission/review/approve/expiry/repeat/revoke semantics unchanged.
Fixed supplies-v1, no input/provider/path choices. New mutable store only
.local/project-local/increment-6/desktop; test paths restricted under I6.
Each explicit action permission-checks BEFORE store/content access and closes
its backend connection. No accepted-store lookups or recovery controls.

New desktop.py Tk window: profile alice/bob (trusted fictional selection), saved
task selector, Request/Load status/Review/Repeat/Revoke; plaintext source and CSV,
provenance/full hashes, outcome/status/stored calculation/model counters.
Launching/reopening constructs widgets ONLY: no DB open/schema/source read/
calculation or automatic refresh. Explicit Load saved status reads metadata only.

Review stores actor/task/exact source+artifact hashes returned by backend. Readonly
display cannot be edited through UI. Profile/task selection change clears pending
token, confirmation checkbox/phrase and protected display, even if switching back.
Approval requires current reviewed selection, checked attestation, manually typed
exact phrase and supplied timezone-aware future expiry; backend validates current
bytes/context/time again. Do NOT silently re-review/adopt changed bytes on Approve.
Set24h expiry button only suggests a value, never approves. Errors clear pending
confirmation/protected display; no fallback computation. Approved reuse calls
existing repeat and shows returned bytes; no new processor/client logic.

New deterministic controller/backend checks and real mapped-window widget tests
under tests/project_local. Actual-window author actions/approvals in disposable
state explicitly labelled SIMULATED; no owner approval inferred. Computer-use
skill read and used for visual inspection/allowed window interactions; no terminal
UI automation, installations or extra screenshot/control helper. Owner default
store remains untouched by author tests. Native owner walkthrough/review gate
remains separate from author window evidence and Verification.


## Author completion checkpoint — 2 November 2026

Implementation/checks ready for separate Verification/owner walkthrough, not
accepted. See evidence/increment-6/readiness.md for all eight mappings, actual
window evidence, failures/fixes, bounds and handoff. Final affected regressions:
37 existing I1/I2 +15 desktop PASS (52 total); live/metadata/network traps0.
Initial combined harness1 failure preserved; corrected temporary-root patch
lifetime then52 passed. Native visual clipping fixed and retested. No backend or
historical data change:258 protected hashes identical,159 historical runtime
files unchanged,0 runtime additions/removals. Original README suffix/contract
prefix retained exactly; owner I6 desktop store absent. All approvals in author
checks SIMULATED; no human artifact approval or independent review inferred.
I&I15:42:48–approximately16:10 Toronto conservatively30m including closing report;
MASTER3 carried =>33/120 charged, at most87 remain less unrecorded shared effort.
Initial evidence before90; checkpoint60 not reached. Stop at completion; separate
Verification and owner walkthrough/acceptance remain. No live AI/runtime metadata,
install, Git operations, stage/commit/push. I4 closure/limits and I5 recovery intact.
