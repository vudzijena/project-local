# Increment 10 author implementation — 5 November 2026

Implementation and Integration owns this bounded assignment; Verification and
owner acceptance remain separate. [Seven-check contract](../../docs/architecture/build-increment-10.md).

Before code: HEAD matches delivered `d4ef07f58654bd1a8c13e3c6199f9c515ff3b0b5`.
The progress diff separately contains the local I9 closeout (23/120, walkthrough
effort unrecorded, step-by-step assistance disclosed) and I10 scope entry; the
untracked I10 contract is another starting input. Preserve their working bytes.
The ignored I10 before.json records source, prior runtime/evidence identities.

Plan: existing checkpoint schema/validation/calculator, I10-only subclass root.
Parent owns one Popen handle and holds the existing writer lock through confirmed
child exit; child runs the inherited operation under that parent-held lock.
No other I10 operation bypasses it. Ctrl+C invokes terminate on that exact handle,
waits and measures monotonic request-to-confirmed-exit against five seconds.
Timeout means unconfirmed, no effect inspection/further operation; parent retains
exclusion while waiting for exit. Recovery is always explicit. Windows only,
cooperating trusted operator and one directly owned worker; no tree cancellation.
Test-only boundaries: after calculation/before checkpoint persistence and after
checkpoint persistence/before publication. Completion race uses post-publication
pause. These delays are not realistic CSV duration.

Started approximately12:04 Toronto; carry3/120, checkpoint60/target90/stop120.
No live AI, runtime model metadata or external service calls.

## Author results ready for separate Verification

All seven contract checks passed in the final author run, within the stated
Windows/direct-child boundary. No owner walkthrough or acceptance is inferred.

| Check | Observed result |
|---|---|
| 1 | The production worker path completed normally, with exact established CSV ending TOTAL,,,31.50, status draft, approval NULL, dispatches/responses0. Completion-before-cancel also preserved the same file. |
| 2 | Actual Windows GenerateConsoleCtrlEvent CTRL_C_EVENT reached a live test supervisor; its production wait/cancel controller terminated its directly owned paused child and waited for exit. Final request-to-confirmed-exit measurements: before checkpoint **0.0088755s**, persisted checkpoint **0.0116669s**, published race **0.0100445s**, all below5s. Reports retain monotonic request and confirmation times, exact worker PID and exit code. |
| 3 | Private pauses labelled before_checkpoint (after calculation, before persistence) and checkpoint_persisted (before publication); published pause exercises the race. These are deliberate fixtures, not realistic processing duration. |
| 4 | Request and recovery contenders failed on writer exclusion before protected reads while the child was paused. Snapshots stayed unchanged after confirmed exit. Explicit recovery blocked the incomplete pre-checkpoint task, recovered eligible prepared bytes with calculation count1 and no approval, and was idempotent. A simulated timeout retained exclusion and reported unconfirmed, without inspecting effects. |
| 5 | Cancellation after publication reported publication_completed and explicit recovery to finalize; existing bytes were preserved. No automatic recovery or rollback was claimed. Normal completion winning the race was also disclosed, with repeated cancellation leaving bytes unchanged. |
| 6 | Bob blocked before launch/content access. Idle cancellation had no effects. Repeated completed cancellation returned its existing report without additional effects. |
| 7 | Final affected run **31PASS**:23 existing I5,4 I10,4 I8. Final I10 fixture-source guard retest **4PASS**. No schema migration or processor/approval semantic change.375 protected hashes matched,233 historical runtime files unchanged with0 additions/removals. Both I8 pins unchanged and actual lookup returned its original stdout hash. |

Final I10 evidence: task IDs
`7b01eb92-63ef-49d1-bb90-3271bef9e2f7`,
`8988586b-2fd0-4f3f-ba18-645ed0f2e7e2`,
`731d7635-0d1c-485c-a238-3a91db5d7bfe`;
worker PIDs30640/28888/5684. None approved. The parent retains the standard
writer lock while the child executes under that lock, including during termination
confirmation. Only the private directly owned child bypasses re-acquisition;
other cooperating commands acquire it normally. Timeout or termination-request
failure cannot claim stopped. Windows waits poll at0.1s so Python handles Ctrl+C.

### Failures, fixes and retained limits

All paths here are under ignored `.local/project-local/increment-10/`.

- `scoped-first.txt`:4 tests,3 failed boundary subcases. Signal helper AttachConsole
  failed with error5 because it already had a console. It now detaches its own
  console first. Failure cleanup had terminated supervisors; resource warnings
  exposed unclosed pipes. Those workers' later absence was confirmed individually
  with OpenProcess error87, recorded in `failed-fixture-absence.json`. No successful
  cancellation time is fabricated for that run. Attempted process cleanup found
  no remaining process and terminated nothing.
- `scoped-retest.txt`:first boundary errored after an actual console signal failed
  to interrupt the supervisor's unbounded Windows wait. The test and cleanup
  timed out. Work paused until worker28184's absence was confirmed
  (`second-failure-absence.json`). Its stop latency is unknown, not a pass.
- Replaced the production unbounded wait with bounded waits. Strengthened private
  fixture cleanup to request cancellation and wait, and added worker cleanup in
  its supervisor finally block. Source review also corrected misplaced adapter
  properties before regression testing. Earlier captures remain.
- `scoped-retest-2.txt`:4PASS; `affected-final.txt`:23 I5 +8 I10/I8 PASS.
  The old I5 test source was unchanged; its work root and private worker were
  relocated to I10 by `regressions.py` and `checkpoint_worker_relocated.py`.
  Those I5 checks include both real child-interruption regressions.
  `scoped-final.txt`:4PASS after the final fixture root guard.
- `actual-console-*/` retains worker calculate/publish/pause events and supervisor
  JSON stdout/stderr. Final three cases are `k0w87b6e`, `vx22u1lx`, `d76ontxk`
  with the `actual-console-` prefix. Worker event guards observed no prohibited
  calls. Parent guards also recorded none. A forcibly terminated child cannot
  emit final audit counters; persisted events are evidence, not invented totals.
- `before.json`, `preservation-after.json` retain all preservation and final
  source identities. Progress local hash starts c7f48c59 versus delivered
  7602ec94; its initial local I9/I10 edits stayed unchanged. The one modified
  original source is checkpoint.py: assigned-root/app-type extension points and
  a default no-op pre-persistence boundary. Checkpoint schema5, calculation,
  validation, approval, expiry and recovery checks are unchanged.
- `i8-handoff.md` matches stdout SHA-256
  `c1be82ff84f18a6cafa035d9a016ab0b5a21876d8e98e9768a8a69841f260fdc`.
  Both registered I7 source hashes match the frozen I8 values.

The timeout test is explicitly **simulated**, with no actual hung process. Real
console tests are author automation, not human keypresses or independent
Verification execution. Existing I5 regression approvals are simulated; I10
creates no approvals. This does not establish process-tree cancellation, survival
of supervisor death, hostile/noncooperating execution, hard real-time deadlines,
power-loss durability, general cancellation or full recovery. Normal CSV is
usually too fast for manual interruption. I4 stays closed with limitations;
independent human reproduction and full-state restore remain unmet.

## Owner walkthrough

From PowerShell in `C:\Users\User\Project-Local`, ordinary execution is:

```powershell
python -B -m src.project_local.cancel_csv --actor alice run
```

Press Ctrl+C to request cancellation if still running. A fast normal completion
may win. Read the confirmed-exit flag, elapsed time and effect; completed
publication is not rolled back. If unconfirmed, do not start other work. Leave
the supervisor running so it retains exclusion while waiting for exit.
No command approves or revokes a result. The owner default store remains absent
before this walkthrough; never reuse an occupied test path.

For deliberately observable **test-only** pauses, run each command once with a
fresh assigned path. Press Ctrl+C after the worker reaches its pause (the parent
prints its worker PID). In a second PowerShell terminal, read the matching
`owner-before-events.jsonl`, `owner-checkpoint-events.jsonl` or
`owner-published-events.jsonl` under I10 and confirm its `pause` event and label
before pressing Ctrl+C in the running terminal. Do not infer the boundary from
elapsed waiting alone.

```powershell
python -B tests/project_local/cancel_worker.py supervisor C:/Users/User/Project-Local/.local/project-local/increment-10/owner-before before_checkpoint
python -B tests/project_local/cancel_worker.py supervisor C:/Users/User/Project-Local/.local/project-local/increment-10/owner-checkpoint checkpoint_persisted
python -B tests/project_local/cancel_worker.py supervisor C:/Users/User/Project-Local/.local/project-local/increment-10/owner-published published
```

Run sequentially, reviewing each confirmed result before proceeding. Expected:
no output exists/incomplete task; checkpoint needs explicit recovery; publication
completed but needs explicit finalization. Before-checkpoint recovery must block;
do not retry calculation automatically.

For the checkpoint case, deliberately invoke recovery only after confirmed exit:

```powershell
python -B -c "import json; from src.project_local.cancel_csv import CancelRecovery, WORK; print(json.dumps(CancelRecovery(WORK/'owner-checkpoint').execute('alice','recover')))"
```

Inspect the returned task/draft/unapproved status, calculations1 and saved CSV.
The analogous owner-published recovery should match existing bytes and finalize,
not overwrite. Production fixed-store commands are `status`, `review` and
`recover` in place of `run`; they act on I10 supplies-v1 only. Record observations,
times, elapsed stop measurements, assistance and discrepancies. Do not copy
these test results into a claimed human walkthrough.

## Verification and budget handoff

Verification and Evidence: review seven mappings, failed and final captures,
exact PID/monotonic timing and surviving-effect reports, lock lifetime, explicit
recovery and preservation. Replaying the four I10 tests creates fresh disposable
captures:
`python -B -m unittest discover -s tests/project_local -p test_cancel_csv.py -v -f`.
No chat was dispatched; this durable handoff is the next review input.

Approximately12:04–12:17 Toronto,5 November. Conservatively charge **13 active
minutes** including reporting, plus3 carried = **16/120 shared charged**. At most
104 remain less unrecorded effort. Checkpoint60 not reached; initial evidence
before90. Stop at implementation completion, before owner acceptance or Git
delivery. No installs, live AI, model metadata, external service calls, staging,
commits or pushes.
