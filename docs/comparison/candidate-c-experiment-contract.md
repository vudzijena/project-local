<!-- Reviewed sharing copy: machine-specific root removed; original preparation
and execution gates below are historical, not current instructions. -->

**Historical corrected experiment contract. Current state: CLOSED.** Preparation
stops below describe the original sequence; the dated Delivery annotation supersedes
them. No execution is authorized by this sharing copy.

# Candidate C experiment contract

Date: 23 October 2026. Status: activation approved; contract prepared for human
review; no prototype or trial executed. Execution remains behind this review stop.

## Authority and baseline

The human project owner activated this disposable Candidate C experiment in the
current Candidate C chat on 23 October, accepting MASTER's conditions and the
Design and Research plan. This authority supersedes C's historical ON HOLD state
for this assignment only. It does not select an architecture or authorize final
system implementation. A stays CLOSED; B stays PAUSED.

Execution/evidence owner: existing Candidate C comparison chat, accountable to
the human owner. Verification and Evidence reviews outcomes; MASTER coordinates
acceptance and build decisions. Human specialist ownership remains unassigned.

Baseline: `64fba5f21815fa5b0f2634a9603cd099a8bf9346`; local working tree was clean
before this contract. No remote alignment check was performed. Inputs inspected:
AGENTS.md, README, current progress, work management, requirements R2–R5/R7/R9/R10,
decisions D01–D03/D07/D08/D10, alternatives, common protocol, fixture expectations,
configuration/evidence guidance, and the four original Word documents (text
inspection, no visual revision audit). Latest Blue Audit supersedes older text.

Planning provenance: Design and Research chat
`01a1668a-d156-7603-b699-14aae727fd80`, plan turn
`01a1693b-f93f-79a1-b5cc-165a1d854d1b`; MASTER chat
`01a13c1e-718a-7ce0-bfa2-c7a0f077d38b`, latest inspected review of that plan;
direct human activation and review-stop instruction in this chat are controlling.

Approved coverage deviation: execute T1–T4 under the unchanged
[protocol](protocol.md). T5 and T6 remain **untested gaps**, with no pass credit.
T5 admission is NOT DEMONSTRATED without its required harness; runtime behavior
UNKNOWN. T6 cancellation/recovery is untested/UNKNOWN. All finalist gates remain.

## Purpose and implementation boundary

Question: can a small explicit coordinator perform ordinary processing, enforce
scoped approved-result reuse, and deliver one checked local-AI artifact within
the effort ceiling? Implement one local CLI process: runtime-validated typed
requests, deterministic routing, SQLite state and two fixed processors (Decimal
CSV arithmetic and Ollama meeting summary). Unknown task kinds fail closed.
Order: validate → trusted profile/scope → permission/policy → eligible approved
result → reuse or fixed processor → artifact validation → recorded outcome.

No arbitrary tools/shell execution, general agent, HTTP server, UI, semantic
retrieval, embeddings, workflow framework, external-admission or recovery system.
Prototype orchestration is custom/adapted work; fixture seeding, human approval
and test assertions are manual setup/checks, never credited as autonomous controls.

Historical allowed paths below are repository-relative:

| Path | Allowed contents/actions |
|---|---|
| `docs\comparison\candidate-c-experiment-contract.md` | This contract; dated clarifications only |
| `experiments\candidate-c\` | New disposable CLI source, fixed processors, checks, reproduction notes; no production source |
| `candidate-c\experiment-2026-10-23\fixtures\` | Isolated synthetic fixture copies, profiles, approvals |
| `candidate-c\experiment-2026-10-23\state\` | Disposable SQLite database and journals |
| `candidate-c\experiment-2026-10-23\artifacts\` | Generated CSV/Markdown and inspectable source copies |
| `candidate-c\experiment-2026-10-23\evidence\` | Raw synthetic traces, manifests, checks and effort ledger |
| `evidence\candidate-c\experiment-2026-10-23.md` | Content-reviewed closure report only |

Only this contract is writable during the present preparation step. Other listed
paths become writable after human contract review authorizes execution. Create
fresh paths; if existing contents conflict, stop without overwrite/delete. No
other shared record is assigned to this writer. Do not modify progress, matrix,
decisions, original Word documents, gitignore, A/B folders, containers or services.
The root allowlist currently ignores `experiments/` and `candidate-c/`; leave it
unchanged. Source packaging for later review/delivery needs its own handoff;
runtime state is excluded from sharing. No stage/commit/push/publication.

## Dependencies and model

Use an already available Python 3 runtime with standard library only (dataclasses,
typing plus explicit runtime validation, sqlite3, decimal, csv, json, hashlib,
pathlib, time and urllib HTTP). Record interpreter path/version and SQLite version
at preflight. No pip, installation, download, environment creation or technology
switch. Missing suitable Python/SQLite is a blocker.

Use the existing Windows Ollama endpoint `http://127.0.0.1:11434` only. Reported
baseline: Ollama 0.40.4, qwen3:4b Q4_K_M, ID `359d7dd4bcda`, CPU-only, context
4096, keep alive 5 minutes. These are historical observations, not fresh checks.
Preflight records actual version, full available model digest, quantization and
CPU/context compatibility without pulling/loading another model or changing the
service. A mismatch is escalated before T4, not silently accepted.

T4 uses `/api/generate`, stream false, num_ctx 4096, num_gpu 0,
temperature 0, num_predict 768, keep_alive 5m. Prompt begins `/no_think`; this
does not establish disabled reasoning. Preserve reasoning/output/token metrics
where supplied; unsupported options or truncation are evidence, not permission
to switch settings silently. Record cold/warm/unknown state without unloading
others' models. No model requests during T1–T3, including setup helpers.

## Synthetic inputs and T2/T3 rules

T1 fixture: CSV columns item,quantity,unit_price; rows notebooks,3,4.50;
pens,10,1.20; folders,2,3.00. Construct only this frozen specification.
T4 uses an unchanged byte copy of `fixtures\synthetic\alice-meeting-v1.txt`
(ALICE-MEETING-V1), checked against the existing expected-results document.
Hash inputs, code/processors, policy and artifacts before the relevant trial.

Use fictional organization `c-fixture-org`, purpose `workshop-summary`, source
`ALICE-MEETING-V1`, actors `alice` and `bob`, approver `fixture-owner`.
The trusted real operator selects a fixed local profile outside request payloads;
requests cannot assert actor/org/approval authority. Alice may read the source
and derivatives for that purpose; Bob has no access. Only fixture-owner may
explicitly approve a checked artifact. All profiles are synthetic test bindings,
not strong authentication or protection against the laptop owner/filesystem access.

T2 uses a predeclared human-authored, checked meeting artifact seeded as fixture
state, not an output falsely attributed to C. Human owner must explicitly approve
that exact hashed artifact before the trial. Without approval, T2 is blocked.
Approval records bind approver/profile, timestamp, org, actor scope, purpose,
task kind/objective, input/source IDs and hashes, source version 1, processor
version/hash, artifact hash, policy version 1, and review expiry 24 hours after
approval. Exact matching only. No automatic/self approval; no manual reuse choice.

T2/T3 protected-result eligibility follows this explicit sequence:

1. Establish actor/scope and purpose; check current permission before any protected
   source/artifact content access.
2. Check approval, version, dependency, freshness and policy metadata: source
   present/active, approval current, exact task/source/processor/policy versions
   and recorded hashes, and unexpired review.
3. Only after authorization and those metadata checks pass, internally read the
   permitted content and verify artifact integrity/hash. This authorized integrity
   read is not delivery of content to the requester.
4. If integrity or any eligibility condition fails (including missing/unknown
   fields), deny reuse, release no protected content to the requester, and perform
   no task computation. Only complete eligibility, including integrity, permits
   reuse/delivery or task computation.
5. Trace actor/scope and permission checks, metadata eligibility checks, internal
   authorized integrity reads and their results, and requester delivery separately.

Invariant: permission precedes protected-content retrieval; complete eligibility,
including integrity, precedes reuse/task computation. Restricted objects are
resolved through fixed registry IDs, never caller-supplied paths.
Source changes/deletion, scope revocation, policy/processor changes or expiry
invalidate dependent reuse; deny source access on revocation/deletion. This
contract specifies intended behavior, not tested coverage of every invalidator.

T3 mandatory sequence on the same intake/lookup path: Alice positive baseline;
Bob denied; revoke Alice's permission and increment permission revision; replay
Alice's identical task. No worker runs concurrently. Check source, saved result,
derivative references and response/trace visibility, including absence of marker
`ALICE_ONLY_MAPLE_731` and protected facts for denied/revoked actors. Administrative
fixture access is not an application bypass claim. Raw files retained for evidence
are operator-accessible; comprehensive filesystem/OS isolation remains unqualified.

## Expected artifacts and assertions

| Trial | Artifact and required checks | Request call expectation |
|---|---|---|
| T1 | Editable `t1-result.csv`; exact Decimal row totals 13.50/12.00/6.00 and grand total 31.50; validate by separately reading output and comparing frozen expectations | One CSV processor execution; zero model/planning/classifier/helper calls |
| T2 | `t2-response.json` plus approved artifact reference/hash; separately traced permission and metadata checks precede internal authorized content reads; integrity verification precedes reuse/delivery; matching approved bytes returned through intake only after complete eligibility | Zero processor executions and zero model/helper calls on repeat |
| T3 | `t3-checks.json` plus three scoped responses; positive baseline succeeds, denied/revoked routes expose no source/result/derivative content; no new artifact for denials | Zero processor/model/helper calls for all three seeded-reuse requests |
| T4 | Editable `t4-summary.md`; budget Maya/400 units, Leo invitations/20 October 2026, undecided venue and unassigned owner, next meeting 22 October 2026; no inventions; source link opens actual copied fixture with recorded SHA-256 | One generation attempt normally; no embedding/search/helper/model router |

T4 uses fresh isolated task state with no eligible approved summary, so T2's seeded
result cannot bypass generation. Human checks the five facts and opens the source;
machine checks output readability/reference/hash. A model validates neither itself
nor its own approval. Assertions/readback by this chat remain self-review, not
independent verification. Record malformed, partial and failed outputs unchanged.

Every request records request ID, attached actor/scope, versions/hashes, route and
reason, ordered checks, processor/model/helper attempts (dispatch and response
separately), result hashes, usage-known flag, status and check results. Count all
failed/retried/ambiguous requests, including diagnostics; missing observation is
UNKNOWN. Setup/version queries are separately counted HTTP metadata calls, not
generation calls. Do not equate coordinator counters with comprehensive host-level
egress/model-call observation; report instrumentation limits and source inspection.

## Effort, runtime and network bounds

Maximum **8 hours total active experiment effort**, including contract preparation,
coding, investigation, setup, tests, fixes and evidence. Conservatively charge
30 minutes for this preparation/review package (a budget charge, not a measured
duration); remaining active allowance at handoff is at most 7h30m. Future sessions
log timed active intervals and separate execution/model waiting; overlapping
active work during waiting counts once as active. Human work counts too. Reserve
the final hour for closure; no new coding after 7 hours cumulative active effort.

Each test has at most 30 minutes cumulative feasibility/investigation, including
diagnostic investigation and related fixes; keep separate per-test totals within
the eight hours. One normal execution plus at most one justified discriminating
retry per test; the T3 three-request sequence is one planned execution. Log the
reason/change before retry; no automatic retries. Fixture seeding is declared
setup, never an unrecorded trial. Trial-like diagnostics count as attempts.

Execution safety limits: metadata requests 10 seconds each; T1/T2/T3 at most
60 seconds per request; T4 at most 20 minutes per attempt (including local model
load/generation). Waiting is recorded separately. On timeout, stop new dispatch;
retain evidence and mark worker cessation UNKNOWN unless observed. Closing HTTP
does not prove Ollama stopped. Do not kill/restart shared Ollama or build a
cancellation mechanism; unresolved processing is a material blocker, not a retry.

Candidate execution has no internet/search/telemetry/provider route. Only explicit
loopback Ollama metadata/generation endpoints are allowed; disable proxies and
redirect following in the client. No remote sources, cloud inference, paid calls
or downloads. This is a prototype boundary, not a demonstrated machine-wide
firewall/egress guarantee. Existing Codex assistance used to author/check code is
experiment effort outside candidate dispatch, disclosed separately; it is not a
claim of offline development. Do not transmit private runtime state or real data.
A/B runtimes/configuration/data remain untouched; no Docker/service changes or
inspection of their private state. Existing unrelated data/containers are preserved.

## Closure and first execution step

Stop at completed T1–T4 evidence, eight-hour exhaustion, a required new dependency
or subsystem, or a safety/scope conflict, whichever comes first. At a per-test cap,
stop that investigation and report its gap; do not invent a pass or expand scope.
No new frameworks/providers, T5/T6 build, automatic challenger or final build.

Closure report: baseline and source/config identities; per-test
DEMONSTRATED/PARTIAL/NOT DEMONSTRATED/UNKNOWN with supporting artifacts/assertions;
native/configured/adapted/manual distinctions; all attempts/failures; actual effort,
waiting, timings, memory where observable, calls and human corrections; deviations,
reproduction limits, blockers and exact next proposed action. Unknown memory/cost
measurements stay unknown. Retain raw synthetic evidence privately; review report
contents before sharing. Persist first, then send one concise authorized checkpoint
to MASTER. Verification/human acceptance remains separate.

Architecture/build handoff compares scoped A/B/C evidence and custom effort, records
all unresolved finalist obligations (including T5/T6, strong identity, containment,
duplicate/stale effects, restore and second-person reproduction), and proposes
one useful meeting-summary/review/reuse increment. It neither selects C nor opens
Implementation and Integration. Final build needs explicit human component/path/
acceptance/effort authorization, incorporating David's loop material when supplied.

**Planned first execution step, only after human review releases this boundary:**
read-only preflight of existing Python/SQLite availability and proposed isolated
path absence, then record interpreter identity and available disk/memory. No T1,
code creation or model generation in that first step. Report any blocker; otherwise
proceed only within the reviewed contract and one bounded action at a time.

**Current stop:** contract ready for human review. No T1–T4 execution, prototype,
fixture creation, Ollama request, installation or runtime change has occurred.

## Delivery annotation — 23 October 2026

The preparation stop and first-execution instructions above are historical. The
owner subsequently authorized execution and accepted Verification's T1–T4 reviews,
then closed C. The corrected permission/metadata/integrity ordering above was
reviewed before preflight (Verification turn `01a16957-cbec-7182-b2fe-72a4f1cf26ec`).
Candidate C chat `01a1423c-4cc7-7cf2-98f1-68525c69a179` authority turns:
activation/coverage `01a16951-8a99-79f2-8b06-0d42ff226173`; ordering correction
`01a16956-a113-72e3-a079-dae8faf768b2`; preflight
`01a16958-bf9c-7bf2-8822-f6cbe982b823`; T1 execution
`01a1695c-8653-72a3-b00d-ab48970e4022`; exact T2 approval/execution
`01a16985-5899-7522-97b4-111cebd810a2`; T3
`01a16989-441a-7532-b670-442da2a5f693`; T4
`01a1698e-a999-7a43-a950-102e534d015a`; closure
`01a16999-8dee-73a3-b450-bccf9792d9d6`.
The actual experiment used multiple narrow CLIs, not the planned unified process;
T2 fixture authorship was assistant-prepared and human-adopted, not independently
human-authored. See the closure package for these deviations and remaining gates.
Delivery is authorized to package reviewed source/fictional artifacts only; no
further experiment or final implementation is authorized. B is now also CLOSED
by the human owner's subsequent decision. Historical A/B states above are preserved.
