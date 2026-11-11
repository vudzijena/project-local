# I13 preparation package — 9 November 2026

**PREPARATION ONLY. Current live-call allowance: zero.** Nothing in this report
releases implementation, application execution, metadata requests, generation,
installation, runtime changes or Git delivery. Implementation and Integration
prepared this review input; Verification and Evidence reviews separately; the
owner decides each release and later exact-result approval.

Authority: [I13 contract](../../docs/architecture/build-increment-13.md) and
[working semester target](../../docs/architecture/semester-completion-plan.md).
David's academic agreement/rubric remains pending. This is the bounded semester
prototype, not completion of the complete recorded system.

## Feasibility and blockers

**Conditionally feasible within16 shared active hours**, using the existing
desktop, SQLite lifecycle, Decimal processor and bounded loopback HTTP exchange.
There is no implementation or live feasibility demonstration in this preparation.
At cumulative4h, stop for the mandatory feasibility decision described below.
No framework, new provider/model, installation or broad rewrite is proposed.

Material integration gaps found by source inspection:

1. I11's desktop assumes CSV and a calculation/status shape; it has no meeting
   task or distinct generation-release control. Add a fixed task selector and
   adapters, preserving the two CSV inputs and separate approvals.
2. App.request explicitly restricts live work to I1 live-* stores. OllamaClient
   accepts historical release IDs and captures only inside I1. Calling those
   methods on I13, renaming the client to bypass the live guard, changing globals,
   or repurposing an old release would be wrong. Build a separately reviewed I13
   request/release adapter; leave those historical guards and fences unchanged.
3. Existing ollama.preflight makes THREE GETs, including /api/ps. Do not invoke
   it for I13's proposed two-GET allowance. A new fixed preflight uses only
   /api/version and /api/tags via the existing bounded exchange primitive.
4. A synchronous20-minute request would freeze the UI. Use one single-flight
   background request with Tk updates on the main thread. This is plumbing for
   one explicit request, not an autonomous loop or model cancellation system.

Execution blockers: implementation is not released; live allowance is zero;
installed Ollama/model/current service identity and GUI readiness were NOT
queried. Exact historical version/digest availability is unknown. A mismatch,
missing prerequisite or need to install/change settings stops execution for an
owner decision. Model suitability/factual adequacy of a new result remains
unknown until the separately released single attempt and human review.
Exact assistance availability is unrecorded. Academic endpoint agreement and
the detailed rubric remain pending; a broader demand requires a scope/capacity
decision, not relabelling this prototype.

## Baseline, local records and source identities

Proposed baseline: owner-reported delivered I11
7b1fdf6348988ac9532ee52cf646d07e1f1b3291. No Git command, Git metadata/ref access,
diff, index operation or fresh HEAD/clean-tree claim was made. Baseline CONTENT
was checked against reviewed sharing manifests, including all five I11 production
payload identities and the unchanged legacy dependencies/fixtures below.
Fresh commit/ref verification, if required for implementation release, remains
with separately authorized Repository and Delivery. Do not infer a clean tree.

The later local records are not baseline bytes: progress includes the I11
closeout56m (30 assisted walkthrough minutes counted once), its separate1m MASTER
charge, I12 preparation/release and CLOSED/BLOCKED prerequisite outcome, and the
new semester/I13 scope. Nancy's actual time/assistance stays unknown. I12 remains
closed without retry. These records and prior preparation failures are preserved.

Current record identities:

| File | SHA-256 |
|---|---|
| progress/README.md | 59bbf5def655c6bea6961a75697d469e6b6616a701768c5ced126bed994835eb |
| docs/architecture/build-increment-13.md | 5f8f75ee62ca03dcba252e62983d517f443b5e418c8a36bc498289466720413c |
| docs/architecture/semester-completion-plan.md | b98326f33d5d26e61bc39917491852b218ddc2845a46792e6df400f5b501a335 |

All following working bytes matched the latest applicable reviewed sharing
manifest: I1 under evidence/build/increment-1; I2/I3/I7/I11 under their increment.
This establishes the proposed inspected payload, not a fresh Git/remote check.

| Source | SHA-256 | Reviewed manifest |
|---|---|---|
| src/project_local/app.py | e9c443449e1929fd4b909ef77868e5056a9e247ddd6bb8cc2599facd554c0601 | I1 |
| src/project_local/client.py | d4129a876345de76c37be632f24a02e783f768084ae9fb44b636b0bc3dee1bb6 | I1 |
| src/project_local/ollama.py | 35384cdd79db776fd3918d8d09c48dade4a67ba05c1995bb4e5be96e6faa51c9 | I1 |
| src/project_local/lifecycle.py | c86f02e3c4489c3b64692ed932a4427e7885d920609289dddf8b901dd620dfdf | I1 |
| src/project_local/selection.py | f96c823bd67174b8b7258ec00f707588dc2375f6047b540a30021313d4d5c68c | I3 |
| src/project_local/csv_totals.py | 15e3b1ce59ea6b4643001250cf491d0002cede5b9f2a99805af8e04b7bd7e226 | I11 |
| src/project_local/desktop.py | 59cb5e360af62490601032dac025984ee35fe2f3485dfa7c56458cf4c3880478 | I7 |
| src/project_local/desktop_model.py | 7eb8c775c6224946fa8a01e26d7ab0175f5c59822dd1bed7df9147bc6a5420f5 | I11 |
| src/project_local/procedure.py | 7c0e54f5895a754dc145a9dfbdb4ff876b91f298b9453af7c935321ed57b3a24 | I7 |
| src/project_local/procedure_desktop.py | 1a57efeae58002f7ae1361a525eecd1fbf25e1af306c47f5de29455515bc3b35 | I7 |
| src/project_local/receipts.py | 27c172a846d35e4b2173beeb15a9d1b513a1795a3adffa7cdbf4ec14f8c4cc44 | I11 |
| src/project_local/receipt_desktop.py | adfdf21040008dd0c444b315f62ebad1cd4df977b97477c8541d1eabcbcf788c | I11 |
| src/project_local/run_live_release.py | 94554e7ecd3ac0b4aa4b9347d5d70f06a6792bfcfd6287c0343ee6e188e92258 | I1 |
| fixtures/synthetic/alice-meeting-v1.txt | ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708 | I1 |
| fixtures/synthetic/increment-2/supplies-v1.csv | 0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c | I2 |
| fixtures/synthetic/increment-7/office-v1.csv | 01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d | I7 |

## Exact proposed implementation scope — not implemented

New files, only after owner implementation approval:

| Path | Responsibility |
|---|---|
| src/project_local/integrated_model.py | Exact three-pair registry, permission-first coordination, scoped CSV adapter, metadata-only summary context, route selection and last-action evidence |
| src/project_local/summary_task.py | I13-only App storage/lifecycle adapter; explicit new-summary request rather than calling legacy App.request; bounded final validation and exact-result review/approval/reuse |
| src/project_local/summary_release.py | Fixed I13 release/config, two-GET preflight, durable per-release budget claims and new local client using ollama.exchange/evidence_write |
| src/project_local/integrated_desktop.py | Reuse ReceiptWindow/source/review controls; fixed task selector, single-flight summary request/progress and clear unreleased/failure/approval states |
| tests/project_local/test_integrated.py | Routing, CSV integration, permission/eligibility, no-startup work and receipt checks |
| tests/project_local/test_summary_task.py | Fake-transport artifact/lifecycle/context/failure/reuse checks |
| tests/project_local/test_summary_release.py | Exact payload/settings, fresh fences, bounded metadata/POST/capture and crash/no-retry cases |
| tests/project_local/test_integrated_window.py | Mapped-window selection, explicit actions, review/approval and async single-flight behavior |

Modify only src/project_local/receipt_desktop.py::main to delegate the existing
entry point to the integrated window, preserving ReceiptWindow's current CSV
behavior/tests; add bounded operator notes to src/project_local/README.md.
Evidence after release stays under evidence/increment-13/ as separately assigned
readiness/review records; raw captures stay ignored. Only this preparation.md is
authorized to be written now.

Leave app.py, ollama.py, lifecycle.py, selection.py, run_live_release.py, existing
fixtures, CSV processor/validation and historical tests/records unchanged.
Do not extend legacy release_selection or relax any I1 path restriction.
The new CSV adapter reuses schema7/ProcedureCsvApp lifecycle and the existing
scoped-adapter construction pattern; the new summary store reuses App's requests
schema and artifact/review/approve/repeat methods, with a distinct current-context
binding. No accepted-store migration or old approval import.

Registry:

- CSV totals + supplies-v1 -> I13 CSV store, existing Decimal/procedure/result checks.
- CSV totals + office-v1 -> same fixed CSV procedure, separate exact result.
- Meeting summary + ALICE-MEETING-V1 -> fixed source and local I13 release only.

No free-form input/model/provider choice. Invalid combinations block before reads.
CSV procedure approval is never summary release authority. Task/input/profile
changes clear pending confirmation, displayed protected data and receipt viewers.
Summary disables CSV-procedure controls with an explicit not-applicable message.

Request order: permission -> exact registry -> current I13 metadata lookup ->
eligible approved exact-result reuse -> only if no result exists, applicable
procedure/live-release admission -> source identity -> new work. Draft, revoked,
expired, unresolved, in-flight, malformed/orphaned or context-invalid prior work
blocks reviewably; never falls through to an older result or replacement work.
Approved summary reuse uses a pure context object and opens no live client,
preflight or historical store. Availability of a consumed release is irrelevant
to eligible result reuse; the result's own context/hash/expiry remains authoritative.

The new SummaryApp must not call App.request with a renamed client to evade its
I1 restriction. It implements its own reviewed I13 request gate, recording
in-flight reservation before dispatch and preserving all ambiguous outcomes.
Binding includes actor/scope, source ID/hash/version, task/purpose/policy,
summary processor/artifact version, model/digest, instruction/full prompt hashes,
exact requested settings and I13 release identity. Review/approval compares current
bytes and context; requires explicit human phrase, exact reviewed hashes and a
future expiry. Selection invalidates the pending reviewed-byte token.

## Frozen proposed paths and collision checks

Base: C:/Users/User/Project-Local/.local/project-local/increment-13/

| Relative path | Purpose |
|---|---|
| csv/ | New CSV schema7 store and two inputs' new artifacts/approvals |
| meeting-summary-01/ | New summary requests store, only fixed meeting task |
| meeting-summary-01/f7152fd8-bbf9-43e5-9e17-7ed47c835bac.v1.md | Proposed fresh task artifact; output hash unknown until generation |
| meeting-summary-01/response-evidence/ | Raw response.bin, transport.json, fields.json, completion.json and stable validation outcome |
| releases/meeting-20261109-01.authorization.json | Later explicit owner authorization, exact limits/context; NOT created now |
| releases/meeting-20261109-01.preflight-started.json | Exclusive durable metadata-attempt fence |
| releases/meeting-20261109-01.version-claimed.json | Reserve sole version GET before invoking transport |
| releases/meeting-20261109-01.tags-claimed.json | Reserve sole tags GET before invoking transport |
| releases/meeting-20261109-01.generation-claimed.json | Reserve sole POST before invocation; never removed |
| releases/meeting-20261109-01.closed.json | Stable completed/failed/unresolved release disposition |
| preparation-tests/ | Later fake-only state/captures, never production authorization |

Fixed proposed release ID: increment-13-meeting-2026-11-09-01. The UUID is a
proposed task identity, not a generated result or approval. The I13 base did not
exist at preparation inspection; nothing above was created. Later release must
recheck all assigned destinations, including dangling symlinks/reparse redirects,
using exclusive creation and fail closed on collisions. No merge, overwrite,
automatic orphan cleanup or changing IDs to bypass a spent allowance.

Historical intent files remain consumed/preserved; observed raw SHA-256 values:

| Under .local/project-local/increment-1/ | SHA-256 |
|---|---|
| live-release-2026-10-26.intent.json | d0db07b1f6a5939e2d2179668a19dc215e5a7bedf9fdca2a1d2f3c2c5feaadde |
| live-diagnostic-2026-10-28-01.intent.json | c02a35163b2b6179772bcaa072abd81d3ebdb33db42efdf4be0877968a2ca32a |
| live-diagnostic-2026-10-28-02.intent.json | 1a9ab0b3f0f8adfbab354f19b045fa8165614d1c4f051a1120c1993cccc04137 |
| live-qwen25-2026-10-29-01.intent.json | 8252dfcdec829b670ce8b0eeedf70e5a18991a0ac584adad05a61cc05e283092 |

No old release-state/approval/fence is an I13 authorization.

Frozen I8 sources were verified directly before and after preparation:

- docs/architecture/decisions.md:
  024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a
- evidence/increment-7/reviewed-evidence.json:
  b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed

Only this preparation report was written. Source and record identities above and
all four consumed-fence hashes were rechecked unchanged; the I13 runtime root
remained absent. No broad prior-store database inspection or full-tree/Git status
verification is claimed by these focused read-only checks.

## Exact prompt and requested settings

Retain existing INSTRUCTION literally, UTF-8,320 bytes, no CRLF conversion:

```text
Summarize the fictional meeting below as concise Markdown bullets. Include the approved budget and person, invitation owner and deadline, venue decision, booking responsibility, and next meeting date. Use only the source facts; preserve undecided and unassigned items. Return only the useful summary.

FICTIONAL SOURCE:
```

The instruction ends with one LF after the colon. Append the entire370-byte
registered source, decoded strictly as UTF-8, retaining its final LF. No extra
system prompt, template, injected task text or old summary. The source begins
FICTIONAL TEST DATA and includes its fictional ALICE_ONLY_MAPLE_731 access marker.

| Identity | SHA-256 |
|---|---|
| Source bytes | ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708 |
| Instruction UTF-8 | a3124e6460204d29096685ea1574dac4fe2f7bbfc944893cf61d3855fa32fac8 |
| Full prompt UTF-8,690 bytes | a021239d12d0f06a0c02177c18b7cad560288ece7d9294e23ab131fc6bcd17cd |
| Requested options, json.dumps(sort_keys=True) UTF-8 | c51688549530af04c7b3a44ec5f146bdb1302db371fdebd6b7f9604963e10295 |
| Request body using existing json.dumps UTF-8 serialization,886 bytes | cb51e5a0b9bfca06f3bc2f2393995f96f790468968b904733186a1bc496a803a |

Proposed payload key order: model, prompt, stream, keep_alive, options. Values:

```json
{
  "model": "qwen2.5:3b-instruct-q4_K_M",
  "prompt": "<exact INSTRUCTION plus registered source, as hashed above>",
  "stream": false,
  "keep_alive": "5m",
  "options": {"num_ctx": 4096, "num_gpu": 0, "temperature": 0, "num_predict": 768}
}
```

The placeholder is explanatory, NOT literal request content. Body identity above
uses actual prompt and Python json.dumps defaults (including ensure_ascii=True),
not this indented illustration. No prompt/settings revision is proposed.

Endpoint only http://127.0.0.1:11434. Expected historical Ollama0.40.4;
model digest357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b.
Requested CPU/context/temperature/output settings are not proof of effective
settings. No /api/ps call to strengthen those claims. Effective settings not
exposed by the released observations remain unknown.

Proposed later bounds: at most1 GET /api/version and1 GET /api/tags, each10s and
128KiB response, no retry; at most1 POST /api/generate, total client deadline1200s,
raw response128KiB; source/final artifact64KiB. Fixed no proxy/redirect/fallback/
compression; reuse existing exchange socket deadline/capture behavior. No I14 call
borrowing, cloud route, provider/model change, downloads or service restart.

## Release and approval gates

1. **Current preparation:** only this document. All network/app calls disabled.
2. **Owner implementation release:** approve the source/test scope and paths;
   fake transports only. It does not authorize metadata or generation.
3. **Verification/owner live release:** only after deterministic gates and
   preservation, explicitly authorize this ID, task, prompt/payload/settings,
   paths, metadata ceilings and single POST. Record human source/date/limits and
   the authorization record's digest. Scope approval cannot manufacture approval.
4. **Explicit operator request:** valid authorization alone cannot run anything.
   Startup/reopen/selection must not preflight or generate. The request checks
   permission and prior eligible reuse first, then live admission/source identity.
5. Reserve each metadata operation before its call. Version/tags identity must
   match before client/POST. Failure/crash seals or leaves a consumed preflight
   fence and blocks reviewably; do not resume/retry automatically.
6. Reserve the single generation durably before transport. One POST opportunity
   is consumed even if dispatch/capture fails or times out. Preserve ambiguous
   accounting, stable reason and raw evidence. Do not create another release or
   change tokens/settings without a fresh owner decision inside I13's same cap.
7. **New result approval:** after valid final draft only, owner checks the five
   fact groups and exact artifact SHA-256 and supplies a new future expiry.
   This approves those bytes, not further live work. Reopen/reuse must preserve
   the same ID, hash and bytes with no metadata/generation call.
8. Delivery requires separate Repository and Delivery authority; no Git operation
   is released by these implementation/live/result gates.

The final field must be response only: complete expected-model response, no server
error, string/nonempty/non-NUL and bounded artifact including provenance. Thinking
is retained separately in ignored capture, never promoted to missing final text
or silently extracted as a successful answer. Thought-only/malformed output blocks.
Do not weaken validation or substitute a historical artifact. Capture bounded raw
bytes before JSON/field/final checks; stable errors contain no server/source text.
Any additional thought-markup policy must be explicit in implementation review,
not a hidden heuristic to rescue the one result.

Owner fact rubric: Maya approved400 units; Leo owns invitations due20 October2026;
venue undecided; booking responsibility unassigned; next meeting22 October2026.
Check no invented resolution/assignment/date. Automatic structural validation
does not establish factual adequacy or perform human approval.

## UI, counters and failure semantics

One existing desktop entry point, fixed task/input choices and no model selector.
Keep source/final draft/provenance/result status visible. Show live authorization
as separate from CSV procedure approval and exact-result approval. Summary
request runs single-flight off the Tk thread; disable task/input/profile/lifecycle
changes while outstanding, return completion through the Tk main thread.
No live calls on preview/status/receipt view/copy. Do not add a cancel button
claiming shared Ollama-worker termination. Window close must disclose outstanding
work; no false stopped/recovered state or automatic second request.

Keep I11 CSV receipts' AI count unknown and measured calculator-invocation
boundary unchanged. For summary, separately observe application POST invocations,
completed/partial response evidence and metadata GET attempts at their actual
transport boundaries; never equate a consumed fence/reserved ledger entry to a
confirmed HTTP dispatch/completion. If observation is missing, use unknown.
No summary calculation counter derived from an outcome label. Keep stored counts,
per-action observations, server-reported usage and test spies distinct.

Monotonic action time spans explicit backend request through return/error and
connection close. Record HTTP/model wait separately from human active effort.
Server token/duration fields are reported observations, not verified resource/
energy/cost measurements. No general savings claim. A client deadline closes its
socket only; model-worker cessation remains UNKNOWN, including after timeout or
window closure. Raw/partial captures are evidence, not approved drafts.

## Deterministic checks proposed — none executed now

All tests use substitute transport responses or local fakes, never a runtime
probe. Use I13 preparation-tests state only after implementation release.

| Gate | Exact deciding checks |
|---|---|
| 1: same interface | Registered three-pair selector, no model choice; two CSV totals31.50/30.50; no I13 state/client/GET/POST on launch/reopen/selection |
| 2: permission/reuse | Deny all routes before source/store/client access; exact registry; newest draft/revoked/expired/tampered/context-invalid/in-flight/orphan blocks; approved reuse before client/preflight construction; no historical-store lookup |
| 3: fake plumbing | Exact source/instruction/prompt/payload digests and settings; complete fake final produces unapproved draft; thinking separately captured; no live services; existing CSV procedure/result semantics and view/copy behavior pass |
| 4: later one live result | Only after separate release: version/tags bounds, fresh claims, single real app POST under this ID, captured fresh response linked to task/prompt; old/substitute/AnythingLLM artifacts cannot count |
| 5: review and reuse | Owner five-fact review and exact-byte/future-expiry confirmation; actor/task selection invalidates pending token; closed/reopened same ID/hash/bytes; all fake POST/GET counts remain unchanged on reuse |
| 6: failures | Missing/empty/nonstring/NUL/oversized final; thinking-only; wrong model, incomplete done, server error, malformed JSON, encoded/redirect/non200/oversized/truncated body; deadline/partial raw/capture I/O failure; no retry, fallback, renewal or worker-cessation claim |
| 7: preservation | I8 hashes and offline lookup after implementation, old runtime/fixture/approval/fence inventory unchanged, new paths only; observer attribution and unknown counters; no receipt grants approval |

Also test double-click/concurrent GUI request, crash between each claim/capture/
dispatch/commit boundary, release/capture collision, symlinks/outside paths,
stale/missing authorization and model/version mismatch. Metadata quotas survive
reopen/crash; denied/reused/ineligible paths make zero transport invocations.
Fake zero counters are test evidence, not evidence of real model behavior.

Affected regression plan: existing I2 CSV, I3 selector, I6 desktop, I7 procedure,
I8 handoff, I9 inspection and I11 receipt suites; legacy I1 transport/capture/
release/lifecycle fake suites if exchange/metadata interfaces are touched.
Do not run historical live runners or reopen consumed releases to test them.
Relocate temporary regression roots/captures to I13 without editing frozen
fixtures/old test records. Broaden tests only for changed paths or failures.

## Time, four-hour feasibility decision and next authority

Preparation20:51:45–approximately21:10 Toronto9 November. Conservatively charge19 active
minutes including reading, identity/AST/hash inspection and this report; carry3m
inside I13 -> **22m/16h shared active charged**, at most15h38m remaining LESS
unrecorded effort. No model waiting occurred; no application/model/test execution.
This is not a new phase allowance. Plan's previously known34m becomes at least53m
including this19m once, not another planning charge; other unknown work remains
unrecorded. Owner must reconcile actual remaining assistance/coordination time.

Proposed cap allocation, not an execution release:

| Cumulative allocation | Decision/output |
|---|---|
| First4h (includes current22m; at most3h38m more) | Scoped adapters + fake transport/GUI vertical slice; CSV semantics preserved; no startup/denied/reuse dispatch. MANDATORY feasibility checkpoint, before any live release |
| Next4h | Complete bounded request/capture/failure and review/reuse integration |
| Next2h | Affected regressions, preservation and author evidence/fixes |
| 45m | Later authorized identity/one-call active supervision and capture review; passive model wait separately logged, active supervision charged |
| 1h | Separate owner fact review, exact approval and reopened reuse observation |
| 2h | Independent Verification, instructions, reporting and separately released delivery |
| 2h15m | Remaining contingency within the same16h hard cap |

At cumulative4h, report actual slice/test results, failures, source identities,
remaining work and consumed budget. Stop for owner reassessment if the independent
I13 adapter needs a broad rewrite, another model/dependency, weakened controls,
more live attempts, unsafe input, altered academic endpoint or missing capacity.
Do not quietly spend the rest on model search. Stop at16h regardless of phase;
no borrowing I14/writing/final-week reserve without owner decision.

Semester dates unchanged: academic/rubric alignment sought11Nov; I13 acceptance
target22Nov; internal freeze29Nov, implementation completion30Nov; final-week
report/demo reserve preserved, submission/demo7Dec. I14/I15 are not released.

Verification and Evidence should review this proposed scope, source anchors,
prompt/settings, fresh release budgets, deterministic gates and feasibility plan.
Return for explicit owner implementation approval; later live approval remains
separate. No scripts/commands here are an execution instruction.
I4 remains closed with limitations; I12 CLOSED/BLOCKED without retry.
Independent human reproduction, full-state restore, broad recovery/cancellation,
production identity/privacy/accessibility and full R11 remain unmet/unqualified.
