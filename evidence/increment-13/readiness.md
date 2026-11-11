# I13 deterministic implementation — ready for Verification, live UNRELEASED

Author: Implementation and Integration. Session began9 November2026 at23:47:16
Toronto, continued10 November. Direct owner implementation release is recorded in
[contract](../../docs/architecture/build-increment-13.md) and progress; the relay
carried28 shared active minutes. Verification preparation review
01a1c3b7-e5ef-7b52-ba6b-4ed74755086f is prior read-only review, not execution.
[Reviewed preparation](preparation.md) remains byte-unchanged.

**Early stop at the completed deterministic handoff.** This is not I13 acceptance,
a real summary or a live release. No Ollama metadata/generation requests were made.
Production csv/, meeting-summary-01/ and releases/ remain absent. Only
preparation-tests exists under I13. All authorizations and approvals exercised by
these checks are explicitly SIMULATED, located inside preparation-tests and bound
to SIMULATED summary context. No owner result was approved.

## Delivered implementation and exact inventory

Eight new source/test files, the existing entry point's main delegation, bounded
README notes and this author evidence. The original contract is retained as an
exact prefix with an authorized technical checkpoint appended. MASTER's progress
and semester plan were not edited. No other existing source/test/fixture/evidence
was changed. No Git commands or Git metadata/ref access, staging, commit or push.
The baseline remains the owner-reported delivered I11 commit in preparation;
content identities were reviewed there, not freshly verified through Git now.

| Path | Bytes | SHA-256 |
|---|---:|---|
| src/project_local/integrated_model.py | 8638 | `6fa2051ad1ff404fba387929036604f6520b3308014138c033b30e4bf5749dd8` |
| src/project_local/summary_task.py | 10610 | `df455f7cf5d3db6ee37bb3bba85faa41e79fdda9ff4bdaae1363e9dbd14162c5` |
| src/project_local/summary_release.py | 11837 | `4cb58f19d717c716846be7a1d8b6e80f9503bdf7614d0f41ae5c44076bf90499` |
| src/project_local/integrated_desktop.py | 7053 | `6749ead42e542b3d0fc384f1377ef2e44ab1b9a9464ddf989e58b580c797df5c` |
| tests/project_local/test_integrated.py | 6085 | `326c3dc290b549509699e404eb2fcf64b8be39a548b3df10c15538a72f0d79b7` |
| tests/project_local/test_summary_task.py | 11293 | `ffe490e31566c31af944f9be653118d73307e5eb985cee8b270e284fdec42665` |
| tests/project_local/test_summary_release.py | 13219 | `2fd4e30a9597e7071dff9bf695b2ef2a6a58536dc5b63a0d157d7c2cff8da211` |
| tests/project_local/test_integrated_window.py | 5743 | `c18ec380c17188ca3620641e15da2ca068453fd5aa313e4bfcdb00878bd81e7a` |
| docs/architecture/build-increment-13.md | 9942 | `b3629176ad25125f4feaa1b65f5330bd205a4e82d0a030dfbdf515491421a520` |
| src/project_local/README.md | 30288 | `49151a1eb20b1467a499402116dc381aac369de8a5e78be19bdd2a12f86d4a4a` |
| src/project_local/receipt_desktop.py | 3007 | `3ce9d52a34de68fe07183023e5b225fd2fc16cc66f61702701d303d6ca2ae9ad` |

- integrated_model.py: fixed three-pair registry, scoped schema7 CSV adapter and
  coordinator; permission/current-context result lookup before new work. CSV
  corruption/orphan ownership blocks replacement. No accepted-store migration.
- summary_task.py: new I13 request gate with App storage/review/approval/reuse;
  deliberately never calls legacy App.request. Metadata-only reuse needs no
  release/client object. Same exact-source/current-binding/hash/expiry checks.
- summary_release.py: fixed prompt/settings and fresh release budgets, two-GET
  preflight and one POST through the existing bounded exchange primitive. Legacy
  preflight(/api/ps), client selection and old releases are not used. Default live
  capability is disabled; the default desktop constructs no release client.
  A fake transport is allowed only inside preparation-tests. A later explicit
  live capability AND applicable owner authorization are necessary for real work.
- integrated_desktop.py: existing source/final/provenance and approval controls,
  fixed task/input selector and single-flight background summary request. All Tk
  updates occur on the main thread, selection/lifecycle locks while outstanding,
  and close warns rather than falsely cancelling the shared model worker.
- receipt_desktop.py changed only in main delegation; the old ReceiptWindow class
  remains unchanged. README's historical bytes remain an exact suffix.

Final prompt/settings identities remain exactly those in preparation. Source
bytes are preserved without newline normalization, prompt690 UTF-8 bytes and
existing-json-dumps request886 bytes; full-prompt SHA-256
`a021239d12d0f06a0c02177c18b7cad560288ece7d9294e23ab131fc6bcd17cd`,
request SHA-256
`cb51e5a0b9bfca06f3bc2f2393995f96f790468968b904733186a1bc496a803a`.
Model/digest, requested4096/CPU/temperature0/output768, streamfalse, keep_alive5m,
GET10s/128KiB and POST1200s/128KiB, final/source64KiB bounds are unchanged.
None of those requested values is evidence of effective runtime settings.

## Acceptance mapping and remaining real gates

| Contract check | Author deterministic evidence / limits |
|---|---|
| 1 | Mapped Tk windows exercise both registered CSV inputs and the fixed meeting task in one interface.31.50/30.50 CSV drafts and fake meeting plumbing pass; no model choice or work on selection/startup/reopen. |
| 2 | Permission/registry first; denied actors before source/store access. Draft/revoked/expired/tampered/context-invalid/in-flight/unresolved/orphan results block without replacement. CSV procedure approval cannot release a summary. Result approval still requires current reviewed hashes and future expiry. Default and pure-summary reuse have no release client construction. |
| 3 | Fake version/tags/POST order, exact prompt/body/options and one-call budgets passed. Capture/final validation, failure paths and offline reuse tested.80 existing affected checks pass. These are fake/author checks, not service/model execution. |
| 4 | **NOT PERFORMED; later live release required.** No fresh real model summary, installed-runtime qualification or AnythingLLM substitution. Production authorization/fences/state absent. |
| 5 | Source/final/provenance inspection and exact-result approval/reopened byte reuse passed with SIMULATED author approvals; no further fake POST/GET. Actual owner five-fact review, new real-result approval/expiry and live-result reopened reuse remain pending. |
| 6 | Partial timeout retained bounded raw evidence, unresolved/no retry/worker cessation UNKNOWN. Missing/empty/nonstring/NUL/oversized/encoding-invalid final, thinking-only, wrong model, incomplete done, server error, malformed JSON/nonobject, encoded/oversized/truncated response,302/500 and capture failure blocked. Crashes after each claim/close leave in-flight/consumed state and do not redispatch. No thinking promotion or weakened validation. |
| 7 | Preservation and offline I8 lookup below. Author observations, test instrumentation, Verification and owner evidence remain separate. One initial regression temp-root deviation is disclosed below, not erased or called authorized. |

## Actual runs, failures and fixes

Raw logs/captures below are inside ignored I13 preparation-tests.

- Prerequisite: actual native Tk8.6.15 window mapped/viewable and normally closed,
  before implementation; no application action/model call. This establishes only
  current author GUI availability, not Nancy's environment or independent reuse.
- summary-first.txt:12 tests,3 errors. Test helpers used read_text() and normalized
  the -text meeting fixture's line endings, so the frozen prompt/source identity
  correctly rejected them before calls. Fixed helpers to decode raw read_bytes;
  source/prompt/validation were not changed. The failed log is retained.
- summary-retest.txt:15PASS. integrated-first.txt:6PASS; integrated-retest.txt:7PASS.
  Additional targeted cases and source review refined labels and guards without
  changing the reviewed prompt/settings or historical guards.
- affected-final.txt:103PASS. Review found the original I8 test fixture had created
  and cleaned temporary copies in its own historical I8 temp directory. That was
  an I13 test-state placement deviation. No historical file/hash/inventory changed;
  directory mtimes were not recorded or reconstructed. The retained harness now
  redirects that test module's tempfile reference into I13, without editing the
  historical test or application globals. This deviation needs Verification's
  review; do not silently describe the first run as fully I13-isolated.
- affected-retest-final.txt:105PASS after redirect; affected-confirmed.txt:105PASS
  on the later source/counter guard revision. Breakdown: I2=19,I3=26,I6=15,I7=6,
  I9=5,I11=5,I8=4, summary-release=8, summary-task=9, integrated=5, windows=3.
- Final targeted source changes block corrupt CSV ownership before replacement,
  preserve unknown CSV counters when admission has no meter, use task-neutral
  labels and construct no default live release object. These were retested in
  integrated-lazy-release-final.txt:9PASS (6 integration,3 mapped window).
  summary-final-checked.txt:17PASS includes added fake wire302/500/raw-overflow
  cases. These targeted counts overlap the105 run; do not sum them as one suite.
- No other failing application test was observed. The counter previously labelled
  clients in early fake captures was renamed generation_admissions: it is a gate
  event, not a claim of actual model initialization. Earlier captures stay intact.

All new fake test cases trap legacy model client/preflight/exchange, SubstituteClient,
real HTTP constructor and socket connection. The delivered low-level exchange was
also exercised against explicitly fake HTTP/socket objects for wire rejection
cases; those are emulated HTTP, not real service requests. Existing regression
sources were unchanged and scoped through temporary per-suite I13 adapters.
I9's regression child restore is a separate existing regression with simulated
approvals, not an I13 live observation. No old live runner executed.

captures/<UUID>/ retains selected partial-timeout and approved-fake-reopen scenarios,
response.bin, transport/fields/completion/validation, SIMULATED release records,
artifacts and scenario.json attribution. Read the scenario label/context before
interpreting expected model strings: they are fabricated transport responses, not
Qwen output. Source test fixtures are removed after checks; retained captures stay
local. Test spies and guards are separate from application receipt measurements.

## Counter, timing and cancellation limitations

CSV receipts retain application AI unknown. If coordinator denial occurs before
constructing the CSV meter, counts remain unknown rather than inferred zero.
Summary receipts observe application POST-wrapper invocations only when an
observer is present; otherwise unknown. They are not confirmed server execution
or model completion. generation_admissions and consumed-fence counts are not
client-construction or HTTP-call measurements. Stored dispatches are persisted
before possible HTTP effect; crash state is explicitly ambiguous, never retried.
Responses can mean retained transport evidence including partial bytes, not a
validated final answer. Do not turn failed or missing observations into zero.

Action timing includes the backend call through return/error/connection close,
excluding UI/status refresh/receipt copy and human review. Raw transport durations
and server-reported usage are distinct observations, not effective-setting or
resource proofs. No general savings/performance/cost/energy claim is made.
Closing a socket/window or a client deadline does not prove shared model-worker
cessation. No model-worker/process-tree cancellation is implemented or qualified.

## Preservation and I8 compatibility

Final snapshot: **573 protected original files identical**, **413 prior runtime files** with0 additions/removals. Original contract bytes remain an exact prefix.

All old source guards, fixtures, stores, approvals, expiries, artifacts and four
consumed I1 fences remained unchanged. The original I11/I12/plan/progress records
and preparation report are intact. Historical README bytes are preserved exactly;
receipt entrypoint differs only by main delegation. The report verifies file bytes
and inventory, not preservation of all filesystem timestamps or host-wide activity.

Both I8 source pins match:

- decisions.md:024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a
- I7 reviewed-evidence.json:b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed

The actual offline I8 CLI succeeded; retained i8-handoff.md SHA-256 is
c1be82ff84f18a6cafa035d9a016ab0b5a21876d8e98e9768a8a69841f260fdc.
before.json, preservation-after.json and preservation-final.json hold comparisons
and final code identities. The earlier after map precedes the allowed contract
append/final targeted changes; use the final map for current identities.
Production I13 root contains ONLY preparation-tests: no csv, meeting-summary-01,
authorization/release fences or production artifact was created.

## Bounded operator/review instructions — no live release

Current authorization is deterministic tests and this handoff only. For separately
authorized reviewer replay, from C:/Users/User/Project-Local:

```powershell
python -B -m unittest discover -s tests/project_local -p 'test_summary*.py' -v
python -B -m unittest discover -s tests/project_local -p 'test_integrated*.py' -v
```

These create fresh local preparation-tests and explicitly SIMULATED approvals;
no real metadata/generation. Do not mistake their fake version/digest/POST for
runtime qualification. The unchanged entry point now delegates to the integrated
UI; default summary requests block as unreleased. No current live activation
command, production authorization or owner summary is supplied by this report.

Before any live step, Verification must review code, logs, captures, scope deviation
and preservation. The owner then decides a separate applicable live release with
the exact prepared identities/limits and an explicit live capability activation
path; default frontend remains disabled. Recheck runtime prerequisites ONLY under
that later authorization. Do not invoke legacy preflight/runner or clear old fences.
A failed/timeout single attempt consumes its opportunity; no automatic retry,
settings increase, model/provider replacement or service restart. A further change
needs a new decision inside the same cap.

After a later real result, the owner must inspect the source/final/provenance,
check Maya400/Leo20October/undecided venue/unassigned booking/22October next
meeting, and personally approve exact new bytes and future expiry. Reopen/reuse
must then be observed without another call. These gates are not satisfied by the
fake approval tests. David's academic agreement/rubric remains pending. I4 stays
closed with limitations, I12 CLOSED/BLOCKED without retry. Independent human
reproduction, full-state restore, broader recovery/cancellation and complete
privacy/authentication/accessibility/R11 qualification remain unmet.

## Feasibility and shared time handoff

The fixed CSV plus fake-summary vertical slice, mapped GUI, failure capture and
exact reuse are demonstrably feasible within the current bounded code scope.
Actual installed identities, model adequacy/effective settings and real-summary
acceptance remain unestablished. No broad rewrite, new dependency/provider/model
or I14 expansion was introduced. Independent Verification has NOT executed or
accepted this implementation yet.

Observed active interval:9 November23:47:16 through approximately10 November00:20
Toronto, including inspection, edits, tests, fixes and reporting. Conservatively
charge **35 active minutes**, carry **28m** as supplied by owner/MASTER =>
**63m/16h shared charged**, at most **2h57m before mandatory cumulative4h STOP**
and **14h57m under the16h cap**, LESS unrecorded owner/other effort. Do not add the
previous preparation ledger again. No real model waiting occurred or was excluded;
all fake/test supervision is included. No phase reset or requirement to consume
remaining allowance. If unrecorded effort brings cumulative work to4h, the
feasibility stop takes precedence.

Stop NOW at the completed deterministic handoff. Recommendation to Verification:
review the bounded code and disclosed temp-root deviation, preservation and fake
plumbing; report blockers/readiness before the owner considers any live release.
No other chat message was sent. No live metadata/generation, installations,
service/default changes or Git operations occurred. No prototype acceptance,
real result approval or delivery is implied.
