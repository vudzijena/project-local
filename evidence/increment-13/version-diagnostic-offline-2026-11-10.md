# I13 offline diagnostic capture repair — author handoff

10 November 2026. Implementation and Integration; ready for separate Verification,
not execution approval or owner acceptance. Authority is the owner-authorized
bounded offline repair relayed by MASTER and recorded in progress/README.md.
The original meeting release remains closed/unresolved. Runtime allowance is ZERO.

## Reporting correction

The preceding final incorrectly described this work as fresh preparation, claimed
no files changed, and charged only three minutes. Those claims are withdrawn.
This report accounts for the whole repair and closing reconciliation. No source
was undone or further implemented during the reconciliation. Historical evidence
and the contradictory final remain attributable; this is a dated correction.

## Exact scope and behavior

Modified src/project_local/ollama.py: optional diagnostic keyword and two helpers.
The default branch remains unchanged. Removing those additions and the keyword
reproduces the retained baseline byte for byte. Legacy releases, fences, classes,
preflight and validation were not rewritten. The diagnostic branch accepts only
GET /api/version with timeout10 and no legacy capture callback.

New src/project_local/version_diagnostic.py: separate default-off CLI/runner with
permission before paths, exact authorization fields/future expiry, exclusive durable
claim before one invocation, collision/redirect rejection and exclusive capture.
Future identity increment-13-version-diagnostic-2026-11-10-01; production root
.local/project-local/increment-13/version-diagnostic-2026-11-10-01/ remains ABSENT.
No production authorization or claim was created. Fake injection is restricted to
I13 preparation-tests. An enable flag is a capability gate, not human authorization.

Fixed endpoint http://127.0.0.1:11434; only one version GET. Whole network deadline
10 seconds, body128KiB, each sanitized metadata/exception record8KiB, exception
graph at most4 cause/context nodes with cycle protection. Capture stores bounded
body/status/completeness/truncation/hash/timing before status/JSON rejection,
including non200. Pre-response body size/hash remain unknown (null), not invented
empty evidence. Exception capture retains class, numeric errno/winerror and graph
links, never unrestricted exception messages, paths, environment or headers.
No retry, redirect follow, tags, ps or generation. Capture failure leaves the claim
consumed and blocks another invocation. Outcomes retain worker cessation UNKNOWN.

New tests/project_local/test_version_diagnostic.py contains nine fake-connection
checks. All test authorizations/output are SIMULATED; no human result approval.

## Actual author checks and retained fixes

- First focused run:9 PASS in3.123s; focused-first.txt retained.
- Inspection refinements: reject whitespace-only authority; use null body size/hash
  before a response; unique retained fake-capture directories avoid rerun collisions.
- Final focused run:9 PASS in4.145s; focused-final.txt retained.
- Affected regressions:13 legacy transport/Qwen configuration checks PASS in0.055s;
  17 existing I13 summary release/task checks PASS in3.333s. affected-final.txt and
  exact affected.py harness retained. Total30 affected checks, zero failures/errors.
- Regression socket.socket/socket.create_connection guard counts:[0,0]. Focused
  tests also trap sockets/listeners and unstubbed HTTP construction. Fake clocks
  exercise deadlines; test durations are not real service/model latency evidence.
- No failed test run occurred. Retained rejection/timeout/refusal/capture-failure
  fixtures are expected SIMULATED cases, not actual runtime failures or diagnoses.
- Source whitespace inspection found no trailing whitespace in the three files.
  No Git diff/check operation or further runtime/test rerun during reconciliation.

Focused cases:success exact bytes/hash and repeat block; sanitized refusal with
numeric OS codes; non200/redirect/malformed body retained before rejection;
oversize bounded prefix; non-reset deadline and partial timeout; graph bounds/cycle/
sanitization; capture collision/failure preserves bytes and consumes claim; default
off/denial/routes/quotas/collisions; invalid/missing/expired authorization and paths.
Affected harness redirects legacy temporary work to I13 and guards real sockets.
It selects relevant offline tests rather than executing historical live runners.

## Preservation and exact non-Git diff

Snapshot before.json contains756 pre-existing file hashes:755 unchanged, only
src/project_local/ollama.py changed, none missing. All583 captured prior runtime
files are unchanged, including original releases, approvals, expiries, artifacts,
fences and old I13 state/evidence. Both I8 pins match the contract. New runtime
files in the reconciliation inventory are52, all under I13 preparation-tests;
this includes fake captures/logs/baseline/diff, not production state. The inventory
precedes this report and excludes subsequently written reconciliation output itself.
Preservation-final.json is authoritative; preservation.json retained an initial
new-file enumeration indexing error (zero new files), corrected without deletion.
No baseline commit/clean-tree claim is made because Git was not used.

Exact unified diff is proposed.diff under the work directory below: retained
ollama-before.py versus current ollama.py, plus both new files against /dev/null.
The legacy reconstruction check returned true. The report is a fourth new/changed
assigned deliverable, separate from the three-file source/test patch.

| File | Bytes | SHA-256 |
|---|---:|---|
| src/project_local/ollama.py | 26991 | efb57edd1b3669ac9288a0fe97f02b7b193bd45e72d27f267ed214694dd685b1 |
| src/project_local/version_diagnostic.py | 7511 | 7904834ef1d7b3143c2a074c0e11d20d81182976981270962b7dc21d14d4dfec |
| tests/project_local/test_version_diagnostic.py | 13032 | 9b9d3cb12fb934d39f36884b13c022da69858710625f80687439f8724023e41e |

Baseline ollama SHA-256: 35384cdd79db776fd3918d8d09c48dade4a67ba05c1995bb4e5be96e6faa51c9

Diff SHA-256: db1887347881ffae5ef66cd582c15f0da47bd905166b26276f54025022a18fd4

- docs/architecture/decisions.md: 024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a
- evidence/increment-7/reviewed-evidence.json: b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed

Retained work directory:
.local/project-local/increment-13/preparation-tests/version-diagnostic-offline-20261110/

## Limits, time and Verification handoff

Author fake tests are not independent Verification, owner observations, successful
runtime diagnosis or service availability evidence. The original failed exchange's
cause remains unknown. A future raw body can contain server-provided text and needs
content review before sharing. Capture failure can leave partial exclusive files;
claim preservation prevents retries, not a claim of atomic full evidence capture.
The network deadline does not bound arbitrary filesystem capture latency or prove
service/model-worker cessation. No external service, model, metadata, installation,
Git operation or production diagnostic execution occurred in this repair.

Start recorded10:59:15 Toronto; work and correction through approximately11:22.
Conservatively charge25 active minutes, including closing/reporting reserve, for
the WHOLE repair/reconciliation. Carry87 ->112/960 shared active minutes; at most
128 minutes before mandatory cumulative240-minute feasibility STOP and848 minutes
to the hard cap, less unrecorded other effort. This replaces the erroneous3-minute
final charge; it is not an additional phase/reset. Model waiting zero.

Verification: inspect the exact patch and source hashes; review optional/default
separation, bounded sanitized capture, exclusive fences, default-off runner and
fake-only test evidence; check preservation-final.json and logs. No new execution
release or authorization is supplied by this report. STOP now for separate
Verification before any diagnostic execution. Do not reset/reopen the original
meeting release. I4 remains closed with limitations; independent human reproduction,
full-state restore and broader cancellation remain unmet. No owner acceptance or
Git delivery is claimed.
