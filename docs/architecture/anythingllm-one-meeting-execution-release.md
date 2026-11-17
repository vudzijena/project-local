# One-meeting AnythingLLM execution release — DRAFT FOR OWNER REVIEW

13 November 2026. **Runtime UNRELEASED.** Owner approval of preparation is not
approval of this draft. This is one consolidated conditional release proposal,
not a new diagnostic package, frontend selection or production qualification.
MASTER routes owner approval; Implementation implements/tests/executes within an
approved release; Verification reviews the exact implementation and evidence.
Design owns this preparation document only. No runtime actions occurred here.

## Authority, accounting and endpoint

The owner's NEW prospective allowance is **300 shared active minutes starting
06:43:49 UTC / 01:43:49 America/Toronto on 13 November**. It REPLACES the old
remainder; it is not added to it. Preserve the old ledger as **at least 205 minutes
plus unresolved effort**, without reconstructing unknowns or claiming the old
120-minute checkpoint/480-minute cap was met. The new allowance still counts
against project hours; report/rehearsal time is not available automatically.

The endpoint is one registered synthetic meeting through the actual AnythingLLM
frontend and coordinator with one fake processing invocation. No real Qwen,
provider/model metadata, paid service or confidential/shared deployment is included.
I13 and its consumed releases/approvals remain untouched. I4 stays closed with
limitations; I12 stays closed/blocked without retry; independent reproduction and
full-state restore remain unmet. A/B/C stay closed. Old I14/I15 do not resume.

## Single permitted topology

Windows browser `http://127.0.0.1:3002` -> Docker published `3002:3001` -> Node
inside the NEW Linux container, listening on its interface at port 3001 -> generic
provider base `http://127.0.0.1:39271/v1` -> bounded Python listener/Bridge -> one
Coordinator/SQLite authority -> injected fake processor/counter in that SAME
container/network namespace. Container loopback is not Windows loopback and does
not reach another container. No `host.docker.internal`, host model URL or host
network mode is permitted. Binding/publication/egress are gates, not observations.

Use ONLY existing image
`sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc`
with `--pull=never`. Missing assets/Python, incompatible source or an unenforceable
network boundary means STOP; no install, image build/replacement or improvised
host-coordinator topology. No external comparison/research campaign is included.

## Shared phase ceilings (not estimates or renewable budgets)

| Phase, including its preparation/checks/fixes | Active-minute ceiling |
|---|---:|
| This consolidated release preparation/review/owner decision | 20 |
| Offline implementation and author checks | 100 |
| Approved prerequisite/setup/frontend execution and bounded corrections | 75 |
| Independent execution-evidence Verification | 35 |
| Owner walkthrough and assistance | 20 |
| Evidence, final disposition and reporting | 20 |
| Protected contingency, allocation requires recorded MASTER/owner decision | 30 |
| **Total** | **300** |

Initial preparation suballocation: Implementation input <=4, Design <=8,
Verification <=4, MASTER total <=4, all inside the first 20. MASTER already charged
1 minute before this document; Implementation reports 2. Each track reports its
actual interval or explicitly rounded charge. Count assistance once; distinguish
idle/runtime waiting from active observation. Unrecorded historical effort remains
historical. Report progress/forecast at 90 and 180 prospective cumulative minutes;
these reports do not automatically pause safe in-scope work. Stop at 300 or sooner
if remaining work is forecast to exceed it, a phase ceiling is reached, or safety,
authority, required assets or scope fail. Do not silently transfer contingency.

## A. Existing exact prerequisite executor

Reuse `network-none-executor-preparation-01/executor.py` under the assigned
Development root. Executor SHA-256:
`13d1f2788c20d66dee0e748ea04a68ef9ca98b3d35b941d9ea1a3ace6b098824`.
Probe SHA-256:
`1e4336fd0c24875d4ac731d547c441e9c9bdb5928c3b920e08e47dbdcfbf0cf5`.
Exact argument vectors and independent static review are in
`../../evidence/realignment/anythingllm-integration-1/network-none-executor-preparation-01/commands.json`
and adjacent `verification.md`; these are repository-relative locators, not commands.

After actual owner approval, the executor's separate release record must bind
these hashes, identity and `runtime_authorized:true` exactly. A generated flag is
not human authority. One absent, unredirected attempt directory and an exclusive
fsynced claim precede changes. Identity:
`skarva-i1-network-none-preflight-20261112-01`. No collision reuse/renaming/retry.

Maximum 7 Docker invocations: exact-name filtered absence check; create; start
--attach; selected-state inspect; stop only if owned/running; re-inspect only if
stop needed; remove only confirmed-stopped owned ID. Normal path 5. Only a full
ID from a successful create establishes ownership. Daemon/access failure is not
absence. Inspect only Running/ExitCode/OOMKilled, never Env/full inspect/logs.

Network none, no ports, read-only root and single read-only probe-file mount,
UID 1000, dropped capabilities, no-new-privileges, no healthcheck; retained resource
limits. Attach <=5 seconds; other CLI <=10; lifecycle <=60 including reserved
cleanup. Combined stdout/stderr <=16 KiB per invocation, retained separately,
maximum 112 KiB. Each selected source read <=256 KiB. No application imports or
startup: Node/package version, three exact source fingerprints and Python >=3.11
only. Killing the CLI is not container cessation. Uncertain create/inspect/exit
retains UNCONFIRMED ownership/disposition; no force cleanup or eighth call.

Missing Python/source, nonzero exit, overflow, timeout, malformed output or
unconfirmed cleanup stops the attempt. Successful collection remains
SOURCE_REVIEW_REQUIRED, not compatibility PASS: expected-source comparison is
still needed. Preserve failed captures. No automatic replacement prerequisite run.

## B. Offline implementation and finite qualification gates

Existing Bridge, Coordinator, control plane, fake tests and staged source are the
starting assets. In-scope reversible work is a bounded listener/supervisor,
fake-only injection and counters, explicit control bootstrap, trusted principal,
request/asset allowlisting and enforcement/capture. No new service/framework or
real model transport. Maintain one task/state authority. Any changed executable,
manifest or capture helper receives offline checks and Verification before use.
An exact, new immutable command/source manifest must identify what is executed.

The old PowerShell BLOCKED throw and activation-gate exit 78 are NOT to be deleted
as a shortcut. Preserve those historical templates. A new reviewed implementation
may replace their role conditionally under an owner-approved version of THIS
release, only after the following gates pass. Approval is not an instruction to
start an inert/unqualified template.

1. **Installed source/assets:** compare the selected installed provider/chat/
   entrypoint identities to reviewed source authority. Hash collection alone is
   insufficient. Use existing pinned evidence, not `latest` or a fresh search.
   Resolve setup prefixes, auth and static entrypoints from those assets. If
   necessary installed source cannot be reviewed under this operation inventory,
   STOP for scope; do not invent source correspondence or extra image inspection.
2. **Fresh state/permissions:** verify only NEW container-volume write locations,
   non-root access and source/path boundaries. No historical mount, `.env`, DB,
   credential, socket or whole-repository mount. No privileged initialization,
   permission weakening or ownership changes to historical data.
3. **Offline startup:** assets must already exist. Disable healthchecks, telemetry,
   agents/tools/MCP, RAG/embeddings, speech/image helpers, fallback and SDK retries.
   Setting names alone do not establish enforcement. No provider `/models` call.
4. **Identity/control:** one locally bound trusted synthetic channel; request text,
   model/provider/user fields cannot grant authority. Configure denial separately
   from message content. No new multi-user login system is required.
5. **Network/bypass:** demonstrate reviewed restriction to host-loopback UI and
   in-container fake endpoint; no host services, external origins or real provider
   are reachable by the workflow/helpers. `--internal` alone is insufficient.
   Ordinary in-scope allowlisting/enforcement is permitted; needing host security
   changes, extra infrastructure or unbounded probes means STOP for scope.

These are internal continuation gates under a later owner-approved release, not
requests for command-by-command approval. Unresolved gate => remain BLOCKED.
Verification records satisfied gates; material alternatives return to MASTER.

## C. Resource and runtime operation inventory

Reuse proposed NEW resource identities only:
`skarva-i1-fake-20261112-01-ui`, network
`skarva-i1-fake-20261112-01-internal`, volumes
`skarva-i1-fake-20261112-01-ui-state` and
`skarva-i1-fake-20261112-01-coordinator-state`.
Config/state/captures stay beneath the assigned
`.local/project-local/skarva-development/anythingllm-integration-1/` boundary and
the existing proposed activation identity. Verify absence, source hashes, path
redirection and port 3002 collision before mutation; uncertainty is not absence.
Never start historical `/project-local-candidate-a` or reuse its mounts.

Maximum **22 additional Docker invocations**, including setup/verification/cleanup,
not 22 per phase: three bounded filtered listings (container, network, the two
volume names); network create; two fresh volume creates; frontend create;
selected configuration inspect; frontend start; ONE bounded in-container local
qualification batch; EIGHT separate control exec operations from section E;
owned frontend stop; stopped-state inspect; container remove; network remove.
The base inventory is 14 plus eight controls = 22. This explicitly revises the
technical input's proposed 14: one ten-second batch cannot wait for interleaved
human review and approval. Exactly 22 is an upper inventory, not a requirement to run
every action. No image pull/build, extra container, wildcard inspect, generic exec
shell or unlisted cp/probe. The single batch must have frozen argument vectors,
allowed functions, input/output hashes and counters; it is not arbitrary code.
Each control exec names only the reviewed program and one allowed action, with
no general shell. Human review occurs BETWEEN commands; no control port is added.
If these operations cannot establish the listed gates or confirm cleanup, STOP
with residual resource identities; no extra invocation is inferred.

Each CLI <=10 seconds and <=16 KiB combined captured stdout/stderr, separate
streams; additional CLI streams <=352 KiB, with live deadline/output enforcement
(<=464 KiB including the seven-call prerequisite).
The qualification batch is local/fake only and must not perform the separately
counted controls, wait on approval or contain frontend submissions.
A not-yet-qualified batch is NOT runnable.
No no-op claim that this inventory already implements supervision or enforcement.

Fresh frontend retains restricted non-root/read-only/capability/memory/CPU/PID
settings from the existing plan, read-only reviewed code, fresh config and only
the two fresh writable volumes. No additional mounts/ports. Node and the bounded
Python bridge/supervisor share the container; bridge binds loopback 39271 only.
Max frontend lifetime 30 elapsed minutes from start; stop before expiry. Owner
unavailability does not extend lifetime. Deadline/cleanup failure is UNCONFIRMED,
not permission to stop historical/shared processes. No automatic restart.

## D. Exact HTTP/setup/asset manifest gate and ceilings

Before frontend start, Implementation freezes the exact method/path, allowed
fields, purpose, origin and response limit of every enabled setup/control/asset
request in a local reviewed manifest. Verification checks it against the selected
installed/pinned source. **Unknown routes/assets currently have allowance ZERO.**
The following are finite classes/upper bounds, not a claim of qualified endpoints:

| Class | Maximum for this entire trial |
|---|---:|
| Explicit setup/bootstrap/auth/workspace operations | 12 HTTP requests/mutations |
| Static same-origin assets, exact frozen paths only | 24 GETs, 8 MiB aggregate |
| Readiness | 2 GETs |
| Actual frontend chat submissions | 4 POSTs |
| In-container bridge completions | 4 POSTs, one per submission |
| Fake processor | 1 invocation |
| Real model, provider metadata, external origins/redirects/helpers | 0 |

Known candidate paths `/`, `/api/workspace/new`,
`/api/workspace/skarva-fake-qualification/update` and its `/stream-chat` are NOT
installed-qualified by their names. App prefix/auth/fields must be resolved first.
No wildcard `/assets/*`, browser auto-discovery, favicon, websocket, analytics,
font/CDN or surprise request is implicitly allowed. Capture/count browser and
server-originated requests separately; unexpected request means stop, not a larger
allowance. Freeze any required initial document/status path inside the above caps.
No endpoint is enabled merely because its source is mentioned here.

HTTP operations <=10 seconds; request and JSON/SSE response <=128 KiB each. Each
asset <=2 MiB within the aggregate 8 MiB cap. Source <=64 KiB; rubric <=8 KiB;
artifact <=64 KiB. Capture bounded plaintext only for synthetic material; no setup
secret/cookie/credential in shared captures. Fresh local auth creation, if required,
must be an enumerated setup action; it cannot require a hosted service or new
identity system. More routes/assets/time or unread auth => STOP, no silent expansion.

## E. One-meeting actions and acceptance

Use one reviewed `notes-v1` synthetic meeting and fixed `meeting <id> revision <n>`
grammar. Its immutable ID/revision/hash/scope/classification/rubric and fixed fake
response are recorded before trial. This one fixture's source/artifact are each
<=4 KiB and rubric <=2 KiB; full control-review serialization must fit the 16 KiB
CLI cap or stop, never silently truncate. Counter and approvals are explicitly SIMULATED
TEST; fake processing is not Qwen quality or true model-token evidence.

At most **8 trusted control operations**: register; review workflow; approve that
workflow; inspect intent; authorize its one fake attempt; switch trusted connector
principal from denied `bob` to permitted `alice` ONCE; review result; approve exact
result with a human-chosen future expiry. This corrects the technical input's six,
adding workflow review and the principal switch. Each is one separately counted
Docker exec, <=10 seconds and <=16 KiB combined output. Use typed control functions with explicit fresh
state/fake injection; no unaudited environment-dependent default Coordinator.
The listener starts with frozen DENIED `bob` binding and no data/approval action.
This is passive test configuration, not authentication of two humans. Register,
workflow and intent actions are trusted operator controls for `alice`, independent
of the current connector principal. Send the SAME valid registered-meeting command
through the actual UI while bound to `bob`: Bridge denies before body decode or
protected source/DB reads. Then the ONE trusted local control exec switches the
listener to `alice` for the remaining three submissions and records the transition.
Prompt text and frontend actor/model fields cannot change that binding. If this
auditable local fixture cannot be implemented safely, STOP; malformed grammar,
unknown source or backend-only denial cannot replace this observation. Attribute
read counters per request, separately from authorized registration reads.
No control approval runs automatically on startup. Human confirmation is not
fabricated or granted by this release; no approval via chat content.

Exactly four intended frontend submissions, no retry:

1. Trusted denied channel/principal: blocks BEFORE protected data access, zero
   processor calls and no protected output. Prove this via actual frontend path
   and instrumentation, not by putting `bob` in prompt text. If frontend cannot
   bind the denied channel safely, report the criterion blocked; do not substitute
   a backend-only test or implement enterprise authentication.
2. Trusted permitted channel with reviewed workflow and explicit attempt admission:
   exactly ONE fake invocation returns a checked UNAPPROVED draft.
3. Duplicate same intent: identical labelled draft; no further processing.
4. After separate human SIMULATED TEST review/approval of source/artifact/context
   hashes and future expiry: frontend returns the exact approved artifact, zero
   additional processing. Metadata/status wrappers are distinct from artifact
   bytes; compare decoded frontend content and retained/storage artifact bytes.

Control-plane actions may occur between submissions. Use captured actual counters,
not labels, for protected-read/processing assertions. Check full display for no
second summarizer, hidden thinking replacement or tool/helper/fallback request.
Missing effective settings/usage remain UNKNOWN. Failure/duplicate/draft does not
grant approval. Second meeting, broader unknown-source, overrides, frontend
post-revocation and unknown-workflow cases are **DEFERRED/UNTESTED**, not passed;
owner approval of this reduced scope is required. Existing backend tests remain
separately attributed and do not establish these frontend observations.

## F. Cleanup, bounded alternatives and final disposition

Freeze owned resource IDs from successful creates. Stop only confirmed owned
running frontend (2-second grace within the 10-second CLI bound); inspect confirms
exit before non-force removal. Remove only owned container/network after required
stopped/empty checks; retain fresh volumes/config/evidence, never prune or delete
historical resources. Failed ownership, state inspection, removal or deadline =>
UNCONFIRMED/STOPPED_RETAINED with exact disposition. No automatic second attempt.
Output errors may contain local paths: retain privately and review before sharing.

Permitted bounded alternatives: return a supported blocked state rather than
process; fail a gate and stop without mutation; stop the owned trial with evidence;
make a routine reversible OFFLINE correction within phase/300 caps before an
unconsumed runtime step, with changed bytes rechecked by Verification. These do
not permit replaying consumed claims/submissions, new network routes, another image,
new source, additional meeting, privilege changes or real provider activation.
An essential correction that requires such changes returns a material scope
decision. No command-by-command approval is needed inside the finally approved
manifest/limits, but unknown prerequisites cannot be treated as passed.

Report one consolidated outcome: demonstrated minimum frontend path with evidence;
blocked with deciding missing prerequisite; or failure with effects/cleanup known
or explicitly uncertain. Include code/config/source identities, actual operations,
counts/timing, simulated versus human authority, failures, owner assistance once,
actual active charges, waiting, remaining gates and final resource disposition.
No full-system, paid-admission, general privacy/cancellation/restore, independent
reproduction, savings or academic acceptance follows. No Git delivery is included.

## Preparation handoff

Design began 06:46:00 UTC. This draft consolidates Implementation's read-only
technical input (2 rounded minutes, turn 01a1d3a7-2b2a-7de0-9d2b-26ba5ecec038),
the reviewed unchanged executor, existing templates and current authority. Its
route/asset and enforcement gates are explicit unknowns, not completed setup.
Only this NEW document is assigned to Design. MASTER routes independent review
and owner approval; do not execute this draft or create release/attempt records.

Design charge: 7 rounded active minutes including document preparation, targeted
reads, checks and handoff, within its 8-minute slice. MASTER 1 + Implementation
2 + Design 7 = at least 10/300 new prospective minutes before Verification and
further MASTER charges. These are not old-ledger deductions or new phase budgets.
One patch-context mismatch during drafting made no edit and was corrected by a
targeted read/reapplication. Both I8-pinned files were rehashed against their
registered identities and match. No other repository record, runtime state or
release/attempt record was written by Design; no application/runtime/Git ran.
