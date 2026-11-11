# I13 fresh owner version diagnostic -02 — preparation/review handoff

10 November 2026. Owner-approved bounded18-shared-active-minute sequence,
relayed by MASTER. This deliverable is OFFLINE PREPARATION ONLY. Verification
must review before MASTER supplies the owner steps. No startup, executable or
environment probe, runtime request, sockets, elevation, installation, download,
service/security/configuration change or Git operation was performed by the author.
No production root, authorization, claim or capture was created for -02.

## Exact changes and checks

New src/project_local/owner_version_diagnostic_02.py copies the reviewed -01
launcher unchanged except two fixed constants: IDENTITY now
increment-13-owner-version-diagnostic-2026-11-10-02 and PRODUCTION now
.local/project-local/increment-13/owner-version-diagnostic-2026-11-10-02/.
The prior launcher and every consumed release are unchanged. Capturing transport
and source/pin identities are unchanged. versus-01.diff shows those two lines;
proposed.diff provides both complete new files against /dev/null, without Git.

Default-off explicit command/confirmation; exact existing Python3.11+, working
directory, source/pin hashes and fresh/nonredirected paths checked offline before
state creation. Authorization expires exactly30 minutes after owner execution
records it; exclusive durable claim precedes invocation. One fixed GET
http://127.0.0.1:11434/api/version,10-second network deadline,128KiB body,
8KiB sanitized metadata/exception, four-node bounded cause/context graph. No retries,
redirects, fallback, tags/ps/show/generation or change to the reviewed mechanics.
No startup readiness probe in the launcher: owner observes foreground startup.

New tests/project_local/test_owner_version_diagnostic_02.py copies the existing
six fake-only checks with only import and disposable-work-root changes. Actual
run:6PASS in0.154s, zero test failures. Guards reject real sockets/connect/unstubbed
HTTP construction. Authorization-command check intercepts writes/invocation into
memory, creates no LIVE authorization. Other test state is explicitly SIMULATED.
Cases: default-off; single route/exact bytes/durable claim/repeat block; sanitized
refusal; source mismatch; existing/unassigned path block; exact30m authorization.
These are author checks, not Verification or owner execution. Inherited broader
capture tests are prior reviewed evidence and were not rerun under this small cap.

Actual offline_checks() passed without creating state or invoking transport.
All772 pre-existing snapshot hashes remain unchanged, including prior consumed
meeting/version/owner-01 releases and evidence/state, prior launchers and both I8
pins. No trailing whitespace findings. Inventory/hashes/baseline/diffs/test log:
.local/project-local/increment-13/preparation-tests/owner-version-launcher-02-20261110/

| New file | Bytes | SHA-256 |
|---|---:|---|
| src/project_local/owner_version_diagnostic_02.py | 9853 | 3c3da0da4df2a63b4af512f422e2405d5d8bc31789465f3935494864106252af |
| tests/project_local/test_owner_version_diagnostic_02.py | 4317 | 45c02780ed4649f01df353fdd1f45e1f4e835bbff8e633d4900e460f85f08f2d |

Full diff SHA-256: 9fc1c01ea2edec89d99c0227f5a9dc778b8b6386417e694c2ab820799c9ca8aa

Versus-01 diff SHA-256: 7fb2ec8e7400099ed046dad35907ef54892cf88dbf6aaba2bc6c261b54cb832e

## Frozen owner steps for review — MASTER releases instructions after Verification

Use two ordinary NONADMIN Windows PowerShell windows outside Codex execution.
No execution-policy/security/environment/configuration change. Record actual start/
end times, active effort, waiting separately, any assistance and its minutes (or
unknown). Owner executable/version/environment readiness is NOT established by
this preparation. Stop on any unmet condition, no workaround or fresh identity.

1. In first PowerShell, from C:\Users\User\Project-Local, run the block below.
   Get-Command performs offline executable resolution only. OLLAMA_HOST is read
   only; do not print the rest of the environment or change any variable. Allowed
   existing value is unset/empty or either exact loopback spelling below. A path
   printed by Get-Command is for local inspection; redact it before sharing.

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $ollamaExe = Get-Command ollama -CommandType Application -ErrorAction Stop
  if ($env:OLLAMA_HOST -and $env:OLLAMA_HOST -cnotin @('127.0.0.1:11434', 'http://127.0.0.1:11434')) { throw 'STOP: unexpected OLLAMA_HOST; do not change it' }
  $ollamaExe | Select-Object CommandType, Name, Source
  & $ollamaExe.Source serve
}
```

   This runs the resolved existing executable ONCE as a foreground process.
   Observe up to30 seconds for its startup/listening line identifying exactly
   127.0.0.1:11434. No readiness HTTP request, port scan, ps/tags/show or second
   startup. Missing executable, startup failure, address-in-use, unexpected bind
   (including0.0.0.0/::), update/download, or no expected readiness by30 seconds:
   STOP project work and report, no second-window request. Do not install/update,
   kill/restart another process, change OLLAMA_HOST or try another port.
   Retain locally up to8KiB relevant startup/readiness/error lines; review/redact
   paths/environment/sensitive content before sharing. Do not share full logs.

2. ONLY if expected foreground startup is observed, leave that window/process
   open. In a SECOND ordinary nonadmin PowerShell from the same repository root,
   run the following exact block ONCE (after applicable release from MASTER):

```powershell
& {
  $ErrorActionPreference = 'Stop'
  if ((Get-Location).Path -ne 'C:\Users\User\Project-Local') { throw 'STOP: wrong working directory' }
  if (-not (Get-Command python -CommandType Application -ErrorAction SilentlyContinue)) { throw 'STOP: existing Python missing; do not install' }
  if ((Get-FileHash -LiteralPath '.\src\project_local\owner_version_diagnostic_02.py' -Algorithm SHA256).Hash.ToLowerInvariant() -ne '3c3da0da4df2a63b4af512f422e2405d5d8bc31789465f3935494864106252af') { throw 'STOP: launcher hash mismatch' }
  python -B -m src.project_local.owner_version_diagnostic_02 --owner-execute --confirm 'ONE VERSION GET ONLY'
  if ($LASTEXITCODE -ne 0) { Write-Host 'STOP: preserve evidence; no retry or workaround' }
}
```

3. Stop after result/failure. Leave the owned foreground server open pending
   agreed owner disposition; no process kill/restart or implicit cleanup command
   is supplied. Record exact stdout/outcome, command hash, actual start/end and
   active assistance time; keep authorization/claim/result/exception/response
   untouched. Inspect raw body locally before sharing any text. Provide sanitized
   result and file hashes for Verification. Never rerun this identity.

Success should report response_received, one application invocation, HTTP200,
body hash/size and safe version. Compare version with frozen0.40.4; another version
is a reported mismatch, not permission to update/downgrade or proceed to summaries.
Failure retains sanitized phase/class/errno/winerror, no retry; absent response/
version is unknown, not proof of model/service absence. One successful version GET
establishes only that owner-context exchange at that time; it does not identify
prior failure causes, model readiness or effective settings. Client closure is
not proof of server/model-worker cessation. Startup observations are owner-reported,
not author or independent reproduction evidence. Receipts grant no approval.

## Time and handoff

Start12:02:30 Toronto. Conservatively charge4 active minutes including preparation,
fake checks, evidence and closing:142 ->146/960 cumulative. Including MASTER1m,
5/18 sequence minutes used;13 minutes remain for Verification, owner execution,
evidence review and coordination, less unrecorded effort. At most94 minutes to
mandatory cumulative240-minute checkpoint;814 minutes under hard cap. No runtime/
model waiting in preparation. Stop if remaining sequence budget is uncertain;
no automatic extension. Owner actual effort must be added, not assumed zero.

STOP now for Verification. No new authorization/fence/state exists and no live
call is performed. MASTER supplies owner steps only after review. Keep all prior
consumed releases closed. No summary release, owner acceptance or Git delivery.
I4 remains closed with limitations; independent human reproduction, full-state
restore and broader cancellation remain unmet.

Instruction syntax check: both frozen PowerShell blocks parsed successfully with System.Management.Automation.Language.Parser, without executing either block or resolving/running Ollama. This is syntax verification only; owner startup/runtime readiness remains unknown.
