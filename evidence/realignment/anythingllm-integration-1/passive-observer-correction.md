# Passive R1 observer correction — offline freeze for Verification

12 November2026. Owner approved offline correction relayed by MASTER. No actual
subprocess/Docker/network/model/frontend/Git action. No reviewed R1 block execution.
Only new capture module, test, exact reference copy and evidence were written.
Application source, progress, Verification report, R1 failure and proposal unchanged.

## Exact correction and test evidence

The old guard treated Windows command-line string as argv and raised before its
counter increment. This defect remains documented in r1-result/r1-findings; neither
is rewritten. New Observer audits string/list/tuple/malformed representations,
counts the audit event BEFORE inspecting optional details and never inspects argv,
cwd/env contents or raises. Observer callbacks catch their own BaseException/errors.
If an observer error occurs, counts are UNKNOWN with observed lower bounds, not an
invented zero. It cannot approve/reject/change the operation it observes.

Capture delegates supplied Popen factory EXACTLY ONCE with unchanged arguments;
a returned Popen object confirms process creation. Original return/exception is
preserved. Return tracing of the unchanged inspect_metadata function records a
completed in-bound dictionary return, not Docker/model readiness or daemon-internal
request counts. This is a separate boundary from audit attempt or process creation.
No extra query/poll/inspection is introduced by counting. Exact R1 implementation
retains its own existing waits/cleanup. Observer tracks no unrestricted messages,
credential/environment/host-path content. Capture stdout retains its existing
bounded whitelist and sanitized failures.

Actual tests:10PASS in0.017s, no failures. Cases:Windows string/argv; exact original
failure reproduced; malformed events; RuntimeError/KeyboardInterrupt/SystemExit
inside observer callbacks nonthrowing; fake success confirms1 created/1 completed;
fake failure confirms0 created/0 completed despite1 audit/Popen attempt; observer
fault cannot prevent factory; failed metadata return is not completion; original
exception/arguments preserved; default-off main; exact block hash/static parse.
Tests replace subprocess.Popen with a rejecting guard and use injected fake factories
and a fake tiny inspect_metadata function. No real process or reviewed runtime block
was executed. No audit hook installed in test process. This is author testing, not
independent Verification or Windows/Docker runtime qualification.

## New files and hashes

- .local/project-local/skarva-development/anythingllm-integration-1/r1_passive_capture_02.py: e1364d318ba44ac0e9d8b85f21dfd60a6cf00208ac097bf1dcba02aef383d4fa (6790 bytes)
- .local/project-local/skarva-development/anythingllm-integration-1/test_r1_passive_02.py: 20640bf3a9767ab91dd1423ee7fcbc6d6a57619d7cd5d19f381bceb35be2b846 (6437 bytes)
- .local/project-local/skarva-development/anythingllm-integration-1/r1-reviewed-block-02.py: 281682e6b647f99bedcf226cda3b77590471c273e2b18da3948ecdcf2d2e3273 (2667 bytes)

Exact new-file diff:.local/project-local/skarva-development/anythingllm-integration-1/passive-observer-02.diff
SHA256 86308c95cfaf3524f2103f3b0bc207c04d634f344011a2dce71693844d1856c1.
The reference block SHA remains281682e6b647f99bedcf226cda3b77590471c273e2b18da3948ecdcf2d2e3273,
byte-identical to the single actual final fenced proposal. Parsed, never executed.
All927 baseline files unchanged except MASTER-owned progress/README.md; all736
prior-runtime hashes and both I8 pins unchanged. Original failed result/findings
and da3864... reviewed proposal hashes match. Full identities above are retained
in passive-observer-02-identities.json. No app/profile/CSV/I13 code/state changes.

## Fresh attempt — proposed only, separate owner approval still required

Identity:anythingllm-integration-1-r1-attempt-02. Fresh exclusive claim/result paths:
- evidence/realignment/anythingllm-integration-1/r1-attempt-02-claimed.json
- evidence/realignment/anythingllm-integration-1/r1-attempt-02-result.json
Neither exists now. A future enabled invocation verifies proposal/block equality,
source SHA and exact repo path/nonredirection, writes a durable exclusive claim
BEFORE execution, and never overwrites/retries a claimed attempt. If capture fails,
claim remains; no automatic recovery or new probe. Capturing errors may leave
incomplete evidence; observer error marks counts unknown. An interrupted process
may leave no result; do not infer zero effects. The existing R1 block is unchanged.

After Verification and NEW explicit owner execution approval only, ordinary
PowerShell at C:\Users\User\Project-Local may run the exact command below.
Flag is capability, never a substitute for human release. Do not run the reference
block directly or reuse previous failure filenames. No installation/elevation/
execution-policy changes. Record actual operator/assistance/context/time separately.

```powershell
& {
  $ErrorActionPreference = 'Stop'
  if ((Get-Location).Path -ne 'C:\Users\User\Project-Local') { throw 'STOP: wrong directory' }
  if ((Get-FileHash -LiteralPath '.\.local\project-local\skarva-development\anythingllm-integration-1\r1_passive_capture_02.py' -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'e1364d318ba44ac0e9d8b85f21dfd60a6cf00208ac097bf1dcba02aef383d4fa') { throw 'STOP: capture identity mismatch' }
  python -B .local/project-local/skarva-development/anythingllm-integration-1/r1_passive_capture_02.py --execute-r1 --confirm 'TWO READ-ONLY INSPECTIONS ONLY'
}
```

Same ceiling:2 formatted read-only Docker CLI inspections, named existing container
then referenced image,10s/16KiB each, unchanged whitelist, no retry/alternate probe,
owned-CLI-only cleanup. Zero app GET/POST/model requests. No exec/start/env/host-
source/log/DB/config/security/install/Git action. A confirmed process is not proof
that the daemon served metadata. Success/malformed/failure returns remain distinct;
no actual frontend-working or readiness claim. No such runtime invocation now.

## Effort, dependencies and remaining integration estimate

Start11:20:24 Toronto; recording2026-11-12T11:26:17.903851-05:00; charge7 active minutes,
including1-minute closing reserve, within8. Carry90 ->97/480 known PLUS unresolved
prior preparation. Nominal23 to120-minute checkpoint and383 to cap
are LESS unknown effort, not guaranteed capacity. Stop now for Verification; no
checkpoint reset, added hours, owner effort estimate or protected writing time used.

Conditional planning range for remaining integration:approximately3.5–6 ACTIVE
hours including roughly2h checks/review/report reserve, ONLY if installed image/
assets are reusable and no dependency/install/major frontend change is necessary.
This is a planning estimate, not measured completion/capacity. Near-term metadata
retry/review could take10–15 active minutes; checkpoint must occur BEFORE further
work if remaining unknown-adjusted capacity is threatened. Current blockers:
qualified installed image/config isolation, trusted channel and no RAG/agent/helper/
SDK-retry bypass, real local counter for full4096 context admission, bounded actual
connector/listener activation and real display/reuse measurements. Missing assets
or inability to prevent bypass would require material scope review, not silent
hours or borrowing report/demo reserve. No proof8h end-to-end feasibility yet.

The actual final documented PowerShell invocation parsed successfully without execution. The runtime block was statically parsed/hash-compared only; no process launched.
