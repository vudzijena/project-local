# Isolated Development fake-provider qualification — PREPARATION ONLY / BLOCKED

12 November2026. Owner-approved20 SHARED active-minute preparation package:
Implementation<=14, Verification4, MASTER2. No runtime permission from this report,
flags, templates or prior owner metadata success. All commands below are proposals.
No Docker/container/listener/app/model request, install/download or Git ran now.
Narrow official pinned-source browsing only, no frontend comparison/research restart.

## 1. Activation identity, baseline and source authority

Fresh identity:skarva-anythingllm-dev-fake-2026-11-12-01.
Future root:C:\Users\User\Project-Local\.local\project-local\skarva-development\anythingllm-integration-1\activations\skarva-anythingllm-dev-fake-2026-11-12-01
Future exclusive claim:C:\Users\User\Project-Local\.local\project-local\skarva-development\anythingllm-integration-1\activations\skarva-anythingllm-dev-fake-2026-11-12-01\claimed.json
Future result:C:\Users\User\Project-Local\.local\project-local\skarva-development\anythingllm-integration-1\activations\skarva-anythingllm-dev-fake-2026-11-12-01\qualification-result.json
ALL ABSENT now. Future executor must verify source/template hashes, exact resource/
port availability and owner release, exclusively/fsync claim BEFORE any changes,
never overwrite/retry or choose another identity after failure. Current plan has
activation_status BLOCKED, claim_now=false, owner_runtime_approval_now=false.

Retained actual R1 owner-attempt03 result SHA
614d04ef0494035be3280daddc2f18fa7063849acc6899d54d8cc14580e0e8cf verified.
It reports historical container EXITED and existing linux/amd64 image/digest
5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc. Historical
/app/server/.env and storage binds writable. Those container/mounts/DB MUST stay
untouched; new workspace in historical DB is not isolation. No historical storage,
.env, source paths or DB inspected/copied. R1 did not qualify application source.

Only existing pinned image sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc;
--pull=never, no build/other image/pull or dependency installation. Pinned upstream
reference commit3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba is research authority,
NOT proof that installed image files equal this source. Actual package/provider/
entrypoint digests need future isolated preflight and independent source comparison.

[Dockerfile](https://raw.githubusercontent.com/Mintplex-Labs/anything-llm/3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba/docker/Dockerfile)
uses Node and an application entrypoint; it does not explicitly qualify the Python
runtime needed by our coordinator. No Python availability assumed. Healthcheck is
built into image; proposal disables it to prevent uncounted probes.
[Entrypoint](https://raw.githubusercontent.com/Mintplex-Labs/anything-llm/3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba/docker/docker-entrypoint.sh)
launches server/collector and Prisma steps; installed availability/no-download
behavior is unqualified. A fresh volume does not establish offline startup.
[Generic provider](https://raw.githubusercontent.com/Mintplex-Labs/anything-llm/3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba/server/utils/AiProviders/genericOpenAi/index.js)
supports the candidate compatible endpoint, but also constructs an embedder.
[Workspace endpoints](https://raw.githubusercontent.com/Mintplex-Labs/anything-llm/3e4f9411b67f2dd7fa9fc6f2b95dfacbda0633ba/server/endpoints/workspaces.js)
include workspace setup and telemetry paths. Environment names/settings alone are
not proof of enforcement; app prefix/full setup route and asset inventory remain
unread/unqualified. Earlier source review already identifies pre-provider agents/
RAG/helper interception. No additional broad source campaign was performed.

## 2. Fresh configuration, writable state and trusted operator

Preparation templates:.local/project-local/skarva-development/anythingllm-integration-1/development-fake-provider-preparation/plan.json and code/.
Staged source is exactly8 required owned Python modules, byte-identical source
copies, read-only mount /opt/qualification. No entire repository, historical
candidate mount, installed packages, database, credentials, model, Docker socket
or unrestricted host path copied/mounted. No existing app source changed.

Proposed new resources only:
- preflight container:skarva-i1-fake-20261112-01-preflight
- frontend container:skarva-i1-fake-20261112-01-ui
- internal bridge:skarva-i1-fake-20261112-01-internal
- fresh volumes:skarva-i1-fake-20261112-01-ui-state, skarva-i1-fake-20261112-01-coordinator-state
- fresh config:C:\Users\User\Project-Local\.local\project-local\skarva-development\anythingllm-integration-1\activations\skarva-anythingllm-dev-fake-2026-11-12-01/config/anythingllm.env (NOT created).

State mounts:frontend /app/server/storage; coordinator's new default state path
inside staged /opt/qualification/skarva tree. No old approval/store migration.
Fresh-volume UID1000 write permissions are UNQUALIFIED and block startup; no chown
of historical data or hidden root initialization implied. Fresh config template
contains only nonsecret setting candidates, no copied .env. Any necessary fresh
login/secret creation is a separately reviewed local setup action, never retained
in shared outputs. Dummy fake-provider key is a shape marker, NOT authentication.

One trusted local synthetic operator only, UI loopback binding. Frontend body actor
fields cannot grant identity; Bridge principal must be bound by reviewed connector
configuration. No enterprise/multi-user/confidential-data qualification. Human
workflow, per-intent fake processing, result review/approval remain separate; all
qualification approvals must say SIMULATED TEST, no production approval/reuse.

## 3. Network boundary and exact proposed create/start commands

Preflight candidate:network=none, no publish, no healthcheck, read-only root, dropped
capabilities/no-new-privileges; overridden /bin/sh preflight reads only package
version,3 exact source hashes and existing Python version. No server/collector or
provider initializes, no requests/download. Missing Node/Python/source => exit78,
STOP, no install. This preflight itself also needs separate runtime approval.

Frontend CANDIDATE ONLY:internal network, host UI127.0.0.1:3002->container3001;
coordinator/fake adapter proposed same-container loopback127.0.0.1:39271, never
published. No host.docker.internal/real model URL or external provider configured.
We have NOT proved published ports on this internal network work, host gateway/
DNS egress is denied, or helpers cannot bypass. --internal alone is NOT accepted
as complete host/egress isolation. That is a HARD BLOCK, not assumed safety.

Exact argument vectors for all14 proposed Docker operations are in plan.json.
Exact create/start PowerShell rendering:proposed-create-start.ps1. It begins with
an unconditional BLOCKED throw; do not remove it as a workaround. The future
frontend entrypoint code/activation-gate.sh unconditionally exits78 and starts
nothing. No bounded HTTP supervisor/listener implementation has been claimed.
These deliberate fail-closed stubs prevent pretending this is activation-ready.

Commands include exact local image with --pull=never; no privileged/host network/
socket/repository mount. Preflight/create/start and frontend/create/start names
are fixed. Before a later approved run, exact new name/network/volume absence and
UI3002 collision check are required; none queried now. Docker metadata whitelist
proposals exclude Env/host sources. On collision/access error STOP, no renamed
resource/retry. Candidate frontend create/start remains BLOCKED even if preflight
succeeds:resolved gates and a reviewed bounded supervisor/config plan are required.

## 4. Fake-provider/coordinator route and zero-real-generation boundary

Proposed path:actual fresh AnythingLLM UI -> compatible provider loopback -> existing
Bridge -> existing Coordinator/SQLite -> ordinary structured handling or injected
FakeWire/Counter -> structural/source-quote checker -> exact buffered JSON/SSE.
No real Ollama transport/default client. Current policy/counter/approvals SIMULATED;
real generation and real-model request caps ZERO. The future fake callback must
match only two synthetic source hashes and atomically refuse a third fake processing
invocation; unknown source fails, no fallback. Counter readings are test instruments,
not qualified4096-model token evidence. Real model/counter remain later gates.

The existing source bundle imports no running client/listener on load. It has no
HTTP server or supervision activation today. Registration/approval/control bootstrap
inventory is not fully wired; don't silently instantiate or auto-approve at startup.
Exact source ID/revision/hash/scope/rubric/context and persisted intents remain one
SQLite authority. CSV/I13 stays in historical host paths, not moved to this container.

## 5. Request/operation budgets and manual setup gates

Current allowed runtime counts:ALL ZERO (preparation only). Future proposed ceilings
in plan.json, not an execution release:
- 1 no-network image/source/runtime preflight; at most14 enumerated Docker CLI
  operations INCLUDING collision checks, verification and cleanup;10s/16KiB each.
- UI initial GET1; readiness GET<=2; provider completion POST<=8 and matching chat
  submissions<=8; each10s/128KiB; fake processing<=2; real model/generation0.
- Trusted coordinator control actions<=10 (register2/workflow approval1/intent
  inspect+admission4/result review+approval2/revoke1), explicitly TEST only.
- Max20 active qualification minutes/30-minute new-container lifetime, no retry.

Setup API routes/required browser asset list and bootstrap controls are NOT fully
qualified; setup_http_requests=0/setup_ui_mutations=0 until exact inventory is
reviewed. No wildcard browser/network allowance hidden under 'manual setup'.
Known pinned-source workspace/new/update and candidate stream-chat paths are
listed with installed-prefix/auth gates in endpoint_plan. Unknown endpoints,
assets, telemetry, title/helper/agent/embed/download/provider metadata routes cap0.
No extra GET /models. No generation used to set up/test provider.

Manual order AFTER new review/release:verify hashes/claim/new resources+port;
network-none preflight; inspect its allowed selected output; STOP on missing asset;
resolve all blockers before any frontend creation/start; create only fresh config/
state/resources; bind trusted synthetic operator; account exact setup/HTTP calls;
then run only the eight scenarios below. If an uncontrolled helper/API call occurs,
STOP owned qualification, preserve evidence; do not broaden limits or expose host.
No pre-approval/flags can substitute for these gates.

## 6. Required REAL-frontend qualification scenarios (not executed)

Eight bounded chat/provider actions, expected fake-processing deltas:
1. Permitted registered meeting A -> structurally checked UNAPPROVED draft:1.
2. Same request duplicate -> identical labelled draft, no new processing:0.
3. After deliberate TEST result review/approval in coordinator control plane,
   request A through frontend -> exact approved-byte reuse:0.
4. Unregistered/denied source intent -> no protected output:0.
5. Actor/tools/provider-override payload -> safe block, no authority granted:0.
6. After coordinator TEST revocation, request A -> review-required block:0.
7. Permitted newly registered meeting B, different facts/rubric -> draft:1.
8. Unknown/free-form workflow -> block/no autonomous processing:0.

Expected total fake calls2, real calls0. Test script must compare actual frontend
returned/storage text to coordinator artifact hash/content; no second summarizer,
reasoning substitution or model postprocessing. Observe duplicate SDK/helper/provider
requests separately from model invocations; unexpected ninth completion stops.
Deny-before-read remains the backend rule. Single-operator frontend does not prove
multi-user permission mapping; synthetic principal-bob denial remains separately
attributed API/fixture evidence until trusted channel mapping is qualified.
SDK retry disable setting, empty CHAT workspace/no docs/pins/uploads, disabled
agents/RAG/tools/MCP/speech/image/router/fallback/telemetry/downloads must be qualified
in the installed isolated configuration, not asserted from setting names.

## 7. Cleanup, evidence, static checks and preservation

Cleanup commands name ONLY the newly defined resources. Stop/remove new frontend
once, remove exited new preflight once, remove only new network after containers
removed; no force/prune/volume removal/recurse. Preserve fresh state volumes/config
and result for evidence. Capture/stop failure is not cleanup success or permission
to kill historical/shared processes. No historical start/stop/removal ever included.
Exact cleanup vectors are in plan.json and count inside14 operations.

Actual offline tests:7PASS in0.051s. Guards forbid Popen/run/sockets. Tests validate
pinned image/no pull, no privileged/host-network/unrestricted UI, real model0,
BLOCKED/fence-absent status, exact staged source hashes and inert entrypoint. No
runtime shell/container/image/HTTP/SKD/browser execution. Existing42 fake-wire
checks/22 affected regressions and retained SIMULATED examples are reused evidence,
not rerun/new coverage. POSIX templates source-reviewed only; no sh execution.
Python syntax and PowerShell rendering are statically parsed, not runtime-qualified.

Prior R1 result SHA614d04ef0494035be3280daddc2f18fa7063849acc6899d54d8cc14580e0e8cf
rechecked; earlier source identities and both I8 pins unchanged. All writes are new
preparation/template paths. No historical captures/stores/approvals/expiries/fences,
application source or shared progress changed. Historical Docker background writes
remain unknown/uninspected; no full-state-preservation/reproduction claim.

## 8. Block status, unread prerequisites, time and handoff

ACTIVATION BLOCKED. Unresolved installed-source/version identity; Python availability;
no-download startup; fresh-volume permissions; bounded listener/supervisor; exact
setup/auth/asset call inventory; internal-publish reachability; host-gateway egress
and agent/RAG/helper/retry prevention. No new dependency/search campaign attempted.
If any requirement cannot be enforced with existing pinned assets, return a scope/
capacity decision; do not substitute network assumptions, new images or real model.
This package is reviewable preparation, not a usable frontend or full activation
implementation. No incomplete item is counted as passed. Source source-file hashes
from future preflight still need comparison, not tag/image-ID equivalence alone.

Author start19:14:06 Toronto, recording2026-11-12T19:25:38.178040-05:00; charge13 active
minutes including1-minute closing allowance, within14 author cap. Carry157 ->
170/480 known PLUS unresolved preparation and unrecorded owner effort. This
preparation uses13/20 shared minutes; Verification4+MASTER2 remain reserved,
not reset/new project hours. Eight-hour cap unchanged. Owner effort not assumedzero.
No model waiting or runtime waiting. Stop for Verification now; no flags or this
report authorize any future claim/create/start/listener/request. No Git delivery.
