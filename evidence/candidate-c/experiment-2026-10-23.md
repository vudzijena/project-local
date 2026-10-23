# Candidate C closure package

23 October 2026. **CLOSED at the approved experimental boundary.** The human
owner explicitly accepted Verification's conclusions for T1–T4 and authorized
closure in the existing Candidate C chat. This package is prepared for human
review. No further trial, prototype improvement, architecture selection or final
implementation follows. A remains CLOSED. B was PAUSED during the experiment
and is now CLOSED by the owner's later Delivery decision; B runtime was not modified.

## Final outcomes and demonstrated scope

| Test | Human-accepted status | Observed evidence |
|---|---|---|
| T1 ordinary processing | PASS / DEMONSTRATED | Editable CSV totals 13.50, 12.00, 6.00, overall 31.50; deterministic intake/Decimal route; zero model/helper calls |
| T2 allowed reuse | PASS / DEMONSTRATED | Explicit human approval bound exact fixture result and metadata; permission → metadata → authorized integrity read → unchanged delivery; zero computation/model/helpers; no operator reuse switch |
| T3 denied/revoked source | PASS / DEMONSTRATED | Same reuse route: authorized baseline succeeded; Bob denied; revoked Alice replay denied; zero protected-file opens, protected response content or computation on denied/revoked requests |
| T4 local AI | PASS / DEMONSTRATED | One local generation produced checked editable Markdown, all five facts, unassigned venue owner, source link/hash and model provenance |
| T5 external admission | UNTESTED GAP | No fake harness or external dispatch test; admission NOT DEMONSTRATED, runtime subcontrols UNKNOWN |
| T6 interruption/recovery | UNTESTED GAP | No cancellation, interrupted continuation, duplicate-effect or stale-worker trial; runtime behavior UNKNOWN |

Each of T1/T2/T4 used one normal attempt; T3 used one declared three-request
sequence. No trial retries, corrections or unexpected trial failures. Earlier
availability failures were preserved, not classified as model-quality failures.
These outcomes qualify only the declared fixtures/routes, not a completed system.

## Implementation and runtime identity

Baseline commit: `64fba5f21815fa5b0f2634a9603cd099a8bf9346`. No commit/push or
remote revalidation occurred. Custom Python prototypes and test harness, standard
library only: `t1_coordinator.py`, `t2_reuse.py`, `t3_sequence.py`, `t4_local.py`.
Python 3.13.2 AMD64; SQLite 3.45.3. The machine-specific interpreter
path is omitted from this reviewed sharing copy; versions are retained.
No new dependency, installation, upgrade, framework or service configuration.

Ollama 0.40.4; qwen3:4b Q4_K_M; digest
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
T4: stream false, num_ctx 4096, num_gpu 0, temperature 0, num_predict 768,
keep_alive 5m. Loaded metadata confirmed context 4096 and zero VRAM allocation.
Existing Ollama was started with owner authorization; last observed running
(process identifier omitted from sharing copy). No closure-time runtime query, stop or unload was performed;
current process/model state is not freshly verified. `/no_think` did not suppress
the returned thinking field. No settings/model change or token extension was used.

This is several narrow CLI entry points and a harness, not a demonstrated unified
application. T1 has no SQLite task state; T2/T3 share their synthetic metadata
database; T4 uses fresh separate task state. This deliberate experimental isolation
does not establish a unified state authority or cross-task lifecycle. T4 uses a
trusted operator/public-fictional scope; it did not reauthorize revoked Alice.

## Effort and performance accounting

| Activity | Active minutes charged |
|---|---:|
| Contract preparation/order correction | 30 |
| Preflight | 3 |
| T1 implementation, run and evidence | 3 |
| T2 preparation | 4 |
| T2 approval recording, run and evidence | 3 |
| T3 harness, sequence and evidence | 3 |
| T4 setup/implementation/checks/evidence | 6 |
| Closure documentation | 3 |
| **Total** | **55** |

These are conservative budget charges, **not 55 minutes of precisely measured
coding time**. Implementation-containing T1/T2-preparation/T3/T4 work totals
16 charged minutes including setup, checks and reporting; pure coding effort was
not timed separately. Start/checkpoint timestamps are in the ledger, but do not
measure every finalization interval. Additional human effort was not reported;
it is unknown, not zero. Earlier preflight non-model waiting was not separated
and was conservatively charged active. These limits preclude a precise person-hour
or maintenance comparison with A/B. The eight-hour allowance was not exhausted;
425 minutes (7h05m) remain arithmetically, **without permission to continue C**.

Measured model waiting separately: **156.21261060005054 seconds** (~2m36s), one
generation call. Active metadata/check work during that interval is included in
active charges; do not simply add both as nonoverlapping person-time.
T4 route elapsed 156.30994859989733s; backend load 10.4504963s, prompt evaluation
7.059525s/174 tokens, generation 138.620516s/569 tokens. T1 internal route
0.02294s; T2 0.01635s; T3 three-request harness total 0.04313s. Different timing
boundaries are disclosed in the detailed records; not matched benchmark results.
Peak whole-system RAM, energy, accepted-task costs and ongoing maintenance unknown.
Model-loaded size 3186108660 bytes is not peak machine RAM.

Call totals: one model generation, zero model calls in T1–T3, zero candidate
helpers/search/embedding calls, and two processor executions (CSV and local
summary). Metadata: 21 attempts, five successful, distinct from generation.
Codex authoring assistance is outside candidate dispatch and charged as experiment
effort; development was not claimed to be offline or free of assistant inference.

## Evidence and artifacts

Historical evidence locators below are repository-relative; the original runtime
folders remain ignored/private. Portable reviewed copies are indexed below:

- Contract: `docs\comparison\candidate-c-experiment-contract.md`.
- Prototype source: `experiments\candidate-c\` (ignored, not committed).
- Isolated run: `candidate-c\experiment-2026-10-23\` (ignored/private).
- Outputs: run `artifacts\t1-result.csv`, `t2-proposed-summary.md`,
  `t2-response.json`, `t3-{positive,denied,revoked}-response.json`, `t4-summary.md`.
- Detailed reports: run `evidence\t1-result.md` through `t4-result.md`.
- Checks/traces: run `evidence\t1-checks.json` through `t4-checks.json`,
  `t1-attempt-1.json`, `t2-attempt-1.json`, `t3-observed-events.json`,
  `t3-*-trace.json`, `t4-attempt-1.json`.
- Approval provenance: run `fixtures\t2-approval-proposal.json` (historical pending
  snapshot), `evidence\t2-human-approval-record.json` and synthetic SQLite state.
- T4 identities/settings/raw response: run `evidence\t4-availability-*.json`,
  `t4-loaded-model.json`, `t4-generation-request.json`, `t4-generation-response.json`.
- Accounting/source identities: run `evidence\effort-ledger.json` and
  `closure-source-manifest.json` (full hashes of all four prototype files).

Meeting input SHA-256:
`ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708`.
Approved T2 artifact:
`4dd54b7828fe9b9366fbf5e7ebe77d0dfd1c97e561d5c0d8fd3e0f9db3429afd`.
T4 artifact:
`8f79cc517e215fa803307d6167aed1c2ac8dd49c76672544fa89c51ac1cee979`.
T2 approval recorded 23 October 16:08:34 UTC, expiry 24 October 16:08:34 UTC;
timestamp denotes processing the explicit approval, not verified message-send time.
Alice remains revoked at permission revision 2 as last checked. No closure-time
runtime inspection was performed. Original outputs and historical reports remain.

This narrative and the reviewed extracts contain fictional results only. No raw
logs, SQLite exports, weights or runtime directory were copied into the sharing set.
Historical ignored paths above remain provenance locators, not portable links.
Delivery prepared the authorized portable inspection copies listed in
[sharing-manifest.json](sharing-manifest.json), [reviewed-controls.json](reviewed-controls.json)
and [reviewed-observations.json](reviewed-observations.json). Source/fixture/artifact
bytes are unchanged; absolute paths in reviewed observations are replaced with
repository-relative locators. Original private records remain unchanged. Reviewed
JSON projections are new documentary summaries, not raw runtime snapshots.
See [source and reproduction limits](../../src/candidate-c/README.md). No replay
was executed and no runnable database or renewed approval is supplied.

## Limitations and unresolved finalist obligations

Human owner accepts Verification's conclusions; underlying execution evidence and
artifact checks here were produced by the same assistant. No claim of independent
test execution, second-person reproduction or security certification follows.
Synthetic operator profiles are not strong authentication. Bob also fails the
fixed Alice binding; T3 demonstrates this route, not general multi-user isolation.
Operator-readable raw files/prior authorized copies are not revoked by the CLI.
Human reviewed/adopted the assistant-prepared T2 fixture; no independent human
authorship or production approval-management workflow is established.

Still unresolved: comprehensive identity/scope enforcement; all outgoing helpers,
search/caches/derived-data containment; invalidation under source changes, deletion,
expiry and changed policy beyond the tested revocation; concurrent mutation safety;
retention and deletion propagation; integrated user review/status/accessibility;
isolated restore, reproducible installation and second-person reproduction; whole-
deployment licensing; broader research/scanned-table/software workloads; repeatable
quality, matched performance/economics and maintenance burden.

T5 specifically leaves permission/payload/destination admission, zero/unknown
budget/pricing denial, bounded reservations, concurrency/retries and ambiguous
charge handling untested. Having no external route does not pass these controls.
T6 leaves actual worker cessation, interrupted checkpoint continuation,
authoritative effect accounting, duplicate prevention and stale-worker exclusion
untested. SQLite records and saved artifacts do not pass durable recovery.
Real confidential data, shared access, paid execution and release remain gated.

## Architecture/build handoff recommendation

Carry forward the exact fixtures/expected outputs, approved hash/version bindings,
permission-before-read/integrity-before-delivery invariant, T3 actual file-open
observations, one-call T4 artifact/provenance and the effort/measurement limitations.
Use those as candidate-derived acceptance examples, not proof to retain C's code.
Compare with preserved A/B findings without reopening either or ranking unmatched
latencies/effort. Explicit ordinary processing and scoped exact-result reuse are
demonstrated useful behaviors; their final component implementation remains open.

At MASTER/human review, decide whether to retain, revise or discard any prototype
part, select a provisional architecture and authorize one useful meeting-summary /
review / approved-repeat increment with named paths, owners, acceptance checks,
loop method and unresolved-gate backlog. No final architecture is selected here.
No build track is opened and no additional tests are proposed as automatic C work.

Closure checks were documentary reads, source identity hashing and ledger/report
consistency only; no candidate or runtime test was executed. This package and
ledger are prepared for human review; no MASTER message or shared coordination/
matrix edit occurred during closure. Exact next action: human review and MASTER
handoff/coordination assignment; no further Candidate C execution authorized.

## Delivery provenance and acceptance — 23 October 2026

Verification chat `01a166a1-c341-7503-8891-4c564a96a9f4` accepted existing recorded
runs in turns:
- T1: `01a1696d-fee1-7fb2-bd05-a9aa47f866c0`.
- T2: `01a16987-ba94-7f90-9f4a-13c0a82e46e4`.
- T3: `01a1698d-0d70-7720-9270-2ea87a36f7e7`.
- T4: `01a16998-1303-7d61-b3fb-5bc68ab376fe`.
- Transition reconciliation: `01a1699f-9d0c-7c43-82c3-78c7b26a8853`.

These were source/artifact/hash/record reviews, not independent test reruns or
second-person reproduction. Human owner accepted the transition and C closure
in the Delivery assignment. Verification identified no evidence issue preventing
a provisional architecture/build decision, but that decision has not been made.

Historical contract preparation gates and closure next-action wording above are
superseded by this Delivery preparation. The current boundary is human review of
the proposed sharing set before staging, commit or push. No runtime queries or
candidate executions were made during packaging. Source remains unchanged;
experimental isolation, approval expiry, unmeasured human effort, absence of T5/T6
execution and all finalist obligations above remain explicit limitations.
