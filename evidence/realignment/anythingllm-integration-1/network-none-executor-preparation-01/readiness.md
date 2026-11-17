# Network-none preflight executor — preparation only

12 November 2026. Owner release relayed by D&R authorizes preparation and independent
review only. Implementation owns only the new executor-preparation and evidence
directories. No runtime, Docker, network, application, model, install or Git action
was performed. No release or attempt claim was generated. Existing activation
BLOCKED guards remain in place. This package grants no execution authority.

## Exact scope and identity

Development directory:
`C:\Users\User\Project-Local\.local\project-local\skarva-development\anythingllm-integration-1\network-none-executor-preparation-01`

Executor: `executor.py`; author-only mocked checks: `test_executor.py`.
Exact proposed argument vectors: adjacent evidence `commands.json`.
Future one-shot identity: `skarva-i1-network-none-preflight-20261112-01`.
Future state directory is under the Development root's `preflight-attempts/<identity>`;
exclusive `claimed.json` and `result.json` reside there. Both attempt directory and
separate `<identity>.owner-release.json` are absent. Identity is independent of the
blocked frontend activation. No auto-renaming or retry after a consumed claim.

Only image:
`sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc`.
Only bind is the existing reviewed preflight.sh FILE, read-only at
`/opt/preflight.sh`. No source tree, historical mounts, credentials, volumes or
Docker socket are mounted. Network none; no ports; read-only root; UID1000;
capabilities dropped; no-new-privileges; healthcheck disabled; tmpfs only /tmp;
existing CPU/memory/PID bounds retained. No default entrypoint/app startup.

Probe bytes remain SHA256
`1e4336fd0c24875d4ac731d547c441e9c9bdb5928c3b920e08e47dbdcfbf0cf5`.
It reads Node package version and hashes exactly three approved files (each
<=262144 bytes), checks existing Python >=3.11 with -B, and imports no app.
No SQLite capability probe or additional source/runtime inspection is included.
The script has LF line endings. Installed source hashes have no approved expected
comparison set yet: successful collection is SOURCE_REVIEW_REQUIRED, never a
compatibility PASS. Any nonzero probe exit or malformed selected output fails.
Missing sources can yield Node nonzero exits other than78.

## Proposed operation and capture limits

Normal five CLI operations: exact-name filtered `docker ps -a` absence check;
create; start --attach; selected state inspect; remove confirmed-stopped owned ID.
If running, insert stop and a second state inspect: maximum seven. Only the
64-character container ID returned by a successful create grants cleanup ownership.
Daemon/access errors do not establish absence. A concurrent name collision fails
create and grants no ownership. No fallback name, alternate image or force removal.

Attach <=5 seconds; other operations <=10 seconds; lifecycle <=60 seconds including
cleanup. Before create/attach the executor requires their full operation allocation
plus30 seconds cleanup reserve. Subsequent calls use remaining lifecycle time.
Each capture reserves0.5 seconds inside its deadline for CLI termination/join.
Reader threads enforce combined stdout/stderr <=16384 bytes while reading;
overflow kills only the owned CLI. At most7 captures =>112KiB maximum retained
stream bytes, separately saved and hashed. Exit status, timeout, overflow, reader
completion/errors, elapsed and within-bound status are recorded. CLI failure or
termination is not container-exit evidence. No output is silently deemed complete.
No Env/host mount-source inspection fields are requested; shared result argv masks
the reviewed bind locator. Local raw CLI errors are retained separately, not printed
or treated as broad system-status evidence; review before sharing their contents.

After attach failure/timeout, inspect the confirmed owned container. Stop ONLY if
Running=true, then inspect once regardless of stop CLI exit. Remove ONLY after
Running=false. Stop/inspect uncertainty leaves cleanup UNCONFIRMED with identity
retained. Failed remove leaves STOPPED_RETAINED. Incomplete create, missing returned
ID, failed initial inspect or exhausted deadline/call cap cannot safely establish
cleanup: retain identity, report BLOCKED/UNCONFIRMED; no eighth operation or retry.
Seven operations therefore do NOT guarantee cleanup under all failures.

OS process creation/termination and scheduling are not hard real-time primitives.
The executor records any elapsed overrun/incomplete CLI exit as failure; strict
wall-clock behavior has only mocked evidence, not Windows runtime qualification.
Do not interpret mocked bounds as proof that every OS failure terminates on time.

## Release and claim

Default invocation stops before any process if the separate release is absent.
A later reviewed owner release must bind exact identity, executor SHA256, probe
SHA256 and runtime_authorized=true, with no extra keys. No such document is supplied
here. A JSON true flag cannot independently prove human authority; the operator
must verify the separate actual human release and reviewed hashes. Paths must be
unredirected, attempt must be absent. Exclusive attempt creation and fsynced claim
precede mutation; failures consume the identity. No release is inferred from this
preparation approval or from test assertions. Review must precede any future command.

## Actual author checks, failure and fix

All tests are SIMULATED with injected operations or mocked Popen. No Docker process
was launched. First run:12/13 passed; deadline-reserve fixture supplied an extra
zero clock tick, so its expected operation count was wrong. Corrected that test
fixture only; original failure log retained. Expanded retest:16/16 passed. After
adding redirected release/state rejection, final16/16 passed. Logs retain all runs.
Checks cover normal5, running7, collision/daemon error, incomplete create, attach
timeout, inspect/stop/remove failures, ownership, malformed probe/OOM, streamed
overflow, deadline, separate streams/exit code, creation failure, default-off and
exact isolation flags. No independent validation or actual preflight is claimed.

Selected preservation hashes are in preservation.json: both I8 pins unchanged,
preflight unchanged, original PowerShell BLOCKED throw file unchanged. Activation
gate remains exit78; application files, historical stores/approvals/expiry/fences,
progress and prior evidence were not written. This is selected-file verification,
not full runtime-store attestation. Exact new-file identities are in identities.json.

## Feasibility, remaining work and time

This small executor is reviewable for a separately released prerequisite attempt;
frontend activation remains BLOCKED. Missing Python, incompatible installed source,
or unavailable required assets stops without installation or an alternate image.
No-network preflight cannot establish internal-network UI publication or egress.

After successful prerequisite collection AND review, the fake-frontend route still
needs a bounded listener/supervisor, explicit fake-only injection/control bootstrap,
trusted operator binding, installed setup/auth/assets route inventory, fresh-volume
write permission qualification, offline startup, UI publication and enforced
helper/agent/RAG/retry/host-egress prevention. Same-container Python/Node namespace
and Node0.0.0.0:3001 remain proposed. Do not expand into production qualification.
Real-model transport/token counting/live-call authority are later separate gates.

Planning estimate only, not authorization or measured delivery: listener/supervisor
and controls45–90min; bootstrap/routes/volumes30–60min; offline/bypass/network gates
60–120min; real-frontend fake cases/evidence30–60min; independent review/reporting
another30–60min. Total195–390min with material unknowns; may not fit the remaining
package. Any missing prerequisite or unenforceable gate requires a scope/budget
decision, not silent expansion. No feasibility pass is claimed.

Author began19:44:02 Toronto. Charge6 rounded active minutes including closing:
183 ->189/480 known, PLUS unresolved effort. Existing120-minute checkpoint is
OVERDUE and cannot be described as met/reset. This preparation uses6 of20 shared
minutes; Verification3, D&R coordination5 and future owner attempt2 remain reserved;
the future owner attempt is NOT released. Eight-hour cap remains unchanged. Unknown
owner effort is not assumedzero. Stop for Verification via D&R; no other diagnostic,
frontend activation or Git delivery follows.
