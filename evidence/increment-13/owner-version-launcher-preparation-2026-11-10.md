# I13 owner-run version launcher — preparation and review only

10 November 2026. Implementation and Integration prepared a separately named
launcher under the owner preparation/review assignment relayed by MASTER.
This is NOT owner execution approval. Do not run the command below until separate
Verification and explicit applicable owner execution release. Current preparation
makes zero network/runtime/model calls, sockets, elevation, installations, service/
security changes or Git operations. Existing consumed identities remain untouched.

## Exact scope

New src/project_local/owner_version_diagnostic.py copies the reviewed runner's
permission, authorization validation, exclusive claim, capture/sanitization and
single fixed GET mechanics, retaining the already-reviewed ollama.exchange optional
diagnostic branch. New identity increment-13-owner-version-diagnostic-2026-11-10-01;
root .local/project-local/increment-13/owner-version-diagnostic-2026-11-10-01/.
Neither directory nor authorization/claim/result/capture exists now. Original
version_diagnostic.py/constants and ollama.py were not changed.

Differences: new fixed identity/root; source/pin hashes and existing Python3.11+
prerequisite, exact working-directory/fresh-path checks; default-off explicit
--owner-execute plus exact confirmation; creation of authorization ONLY when the
owner executes. Authorization expires exactly30 minutes after recording. Exclusive
claim before invocation, fixed loopback GET /api/version only,10-second whole
network deadline,128KiB response, each8KiB sanitized metadata/exception, maximum
four cause/context nodes with cycle protection. No pre-probe/retry/redirect/tags/
ps/show/generation/fallback or automatic setup. Root/auth creation does not dispatch
until the reviewed claim gate. Failure consumes/retains evidence, never auto-retries.

New tests/project_local/test_owner_version_diagnostic.py uses fake HTTP/socket
objects and in-memory command authorization; no LIVE file was written in these
checks. SIMULATED state is under I13 preparation-tests and removed on completion.
Its mode is SIMULATED, even though the copied context string describes the future
owner-reported execution context; tests do not establish that context. Normal
nonadmin PowerShell/outside-Codex execution context is owner-reported, not attested
by the launcher. Request presence/count does not prove server receipt on failure.

## Actual offline checks, failure and correction

First six-test run:5PASS/1FAIL. The supposed outside path was inside the permitted
disposable-test root, so the rejection assertion was invalid. Corrected only that
fixture to an actually unassigned sibling path; retained fake-checks.txt unchanged.
Final six-test run:6PASS in0.135s, fake-checks-final.txt. Covers default-off no
checks/files, exact single route/body/claim and repeat block, sanitized refusal,
source mismatch rejection, existing/unassigned path rejection, exact thirty-minute
authorization and gated command invocation through mocks. Socket/socket-connect/
unstubbed HTTP guards assert no real construction. This is author testing, not
independent Verification or owner reproduction. Inherited broader capture limits
are supported by the earlier reviewed nine focused/30 regression checks; not
replayed here. No runtime prerequisite/service availability claim is made.

Ran actual offline_checks() once with current paths and reviewed source hashes;
it returned the fresh assigned path without creating it or invoking transport.
All764 pre-existing snapshot file hashes remain unchanged, including both consumed
releases/captures/state, historical evidence, both I8 pins and previous launcher.
Exact full new-file diff proposed.diff plus launcher-versus-reviewed.diff retained.
No trailing whitespace findings. Baseline copies/inventory/logs are in:
.local/project-local/increment-13/preparation-tests/owner-version-launcher-20261110/

| New file | Bytes | SHA-256 |
|---|---:|---|
| src/project_local/owner_version_diagnostic.py | 9853 | 03d5c8464598058a5fd453ac40620e933cf523dc424236993946bfc88df6e1ce |
| tests/project_local/test_owner_version_diagnostic.py | 4311 | e314f4427929ee9775f61481cf8f8e5327c8b510a31c82e0e80c6547d5407d70 |

Exact new-file diff SHA-256: 2cbefa1b115cb35e49f699faee6872a505a73dace688a7e9087dcc8baf028aac

## Frozen owner instructions — not released for execution yet

Use an already available ordinary, non-elevated Windows PowerShell OUTSIDE Codex
command execution. Do not change execution policy, security settings, service or
Python installation. Start/end timing and assistance records are manual, not
inferred as zero. If Python is absent/too old, any hash/path mismatches, collision,
permission/capture/request error: STOP and preserve files. Do not rerun, choose a
new directory, elevate, install, restart or probe. Request a new owner decision.

After separate review/execution release, run this exact single command from
C:\Users\User\Project-Local. The hash gate precedes module execution:

```powershell
& {
  $ErrorActionPreference = 'Stop'
  if ((Get-Location).Path -ne 'C:\Users\User\Project-Local') { throw 'STOP: wrong working directory' }
  if (-not (Get-Command python -CommandType Application -ErrorAction SilentlyContinue)) { throw 'STOP: existing Python missing; do not install' }
  if ((Get-FileHash -LiteralPath '.\src\project_local\owner_version_diagnostic.py' -Algorithm SHA256).Hash.ToLowerInvariant() -ne '03d5c8464598058a5fd453ac40620e933cf523dc424236993946bfc88df6e1ce') { throw 'STOP: launcher hash mismatch' }
  python -B -m src.project_local.owner_version_diagnostic --owner-execute --confirm 'ONE VERSION GET ONLY'
  if ($LASTEXITCODE -ne 0) { Write-Host 'STOP: preserve evidence; do not rerun or troubleshoot' }
}
```

Before executing, record actual local start time, ordinary/nonadmin PowerShell
context, command/script hash and any assistance already received. After it returns,
record end time, actual active minutes, waiting separately, assistance provider/
minutes or unknown; exact stdout/exit result. Never report unknown time as zero.
Return the sanitized result and filenames/hashes for Verification. Inspect captured
raw response.bin locally before sharing its text; the command prints sanitized
metadata/safe version, not raw body or unrestricted exception messages. Do not
email/paste unreviewed body or local paths/credentials. Expected success reports
response_received plus status/version/hash and application_invocations1; failure
reports unresolved plus sanitized class/codes/phase and retains claim. No response
means version/status unknown, not proven absence. Success establishes one owner-
context version exchange then, not model readiness, prior-failure causation or
permission for a summary. Client timeout does not prove service-worker cessation.

## Budget and handoff

Start11:37:49 Toronto. Conservatively charge5 active minutes through preparation,
checks/fix/evidence/closing:126 ->131/960 cumulative. Including MASTER's1-minute
dispatch,6/15 preparation/review subcap used;9 minutes remain for Verification/
coordination, less other unrecorded effort. At most109 minutes before mandatory
cumulative240-minute checkpoint;829 minutes to hard cap. No model waiting.
Owner execution remains a later separately authorized budget/action, not performed.

Verification should inspect both diffs, source dependencies/pins, default-off
command, authorization/claim ordering and focused logs/failure correction. STOP
now before owner execution. Original failed releases remain consumed; no approval
or retry authority was manufactured. I4 remains closed with limitations; independent
human reproduction and full-state restore remain unmet.
