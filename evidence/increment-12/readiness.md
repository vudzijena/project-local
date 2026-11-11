# Increment 12 preparation — ready for separate Verification, not execution

9 November 2026. Implementation and Integration prepared the frozen clean copy.
[Approved seven-check contract](../../docs/architecture/build-increment-12.md).
**Nancy must not execute yet.** Package readiness awaits Verification's review and
owner confirmation. Eligibility/agreement are owner-reported; Nancy's environment
and actual independent execution are not established. No reproduction pass,
artifact approval or owner acceptance is claimed.

## Baseline and local edits

HEAD was verified as `7b1fdf6348988ac9532ee52cf646d07e1f1b3291`. All12 delivered
source/fixture payloads were read from that exact commit and matched working bytes.
The local progress diff separately contains the I11 closeout (56 recorded delivery
minutes including the30 walkthrough minutes counted once, plus1 separate MASTER
minute) and I12 scope. Progress local SHA-256
`247f81facca7caf41a53904fdb414eec8b7bf5a8cedd9e32530776f5cf1f6248`
versus delivered
`19b41d89738cc7f5dcf9751b935ea78ffc6fcf1766fd13d34e6514f916fec888`.
That local record and the untracked I12 contract were preserved, not counted as
baseline payload. No remote verification, staging, commit or push.

## Prepared artifacts and frozen identities

All artifacts below are under ignored `.local/project-local/increment-12/`.
Send for review only; do not send the whole directory to Nancy. It also contains
retained pre-freeze drafts and preparation captures which are not operator inputs.
The intended handoff is **project-local-i12-nancy.zip plus START-HERE.md**, with
identities confirmed from this report/FINAL-IDENTITIES.json after review.

- Archive: `project-local-i12-nancy.zip`, **29855 bytes**, SHA-256 `deaec83a7c1ed4fcee5dfcbb0830f929c338250b914ada734a0b2e9a01c0f5de`.
- INVENTORY.json: `5ca5ed61fb8b9da55ab0b7dce7d94ede80e9a5d3f1882b0a9e7e0c7aca150052`.
- Frozen OPERATOR.md: `c40d54a22a57d38135643a9c5dbfe5d0177d55e6e9276804878993869a452b0d`.
- Blank OBSERVATION-FORM.md: `7e427c6dd0a6785b366a87c10b38eaf5a68d4b25fd87946f2fdc72dc3fc68315`.
- Frozen outer START-HERE.md: `1ab638c17b72536d0ac0579552a7c21d93ba7ea749726542f7aa994dd57e2336`.

The ZIP has exactly15 files:10 required delivered Python files,2 registered
synthetic fixtures,2 new frozen documents and the inventory. `src` uses Python's
namespace-package behavior; delivered project_local/__init__.py is included.
Source client.py is needed for constants imported by app.py; it initializes no
model. Office CSV is required by the reviewed two-input manifest although Nancy
must exercise supplies only. Unused meeting/malformed fixtures, live transport,
other increment entrypoints, tests, prior evidence and runtime stores are excluded.

Exact archive inventory (SHA-256 refers to raw bytes):

| Path | Bytes | SHA-256 |
|---|---:|---|
| OBSERVATION-FORM.md | 4568 | `7e427c6dd0a6785b366a87c10b38eaf5a68d4b25fd87946f2fdc72dc3fc68315` |
| OPERATOR.md | 10706 | `c40d54a22a57d38135643a9c5dbfe5d0177d55e6e9276804878993869a452b0d` |
| fixtures/synthetic/increment-2/supplies-v1.csv | 70 | `0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c` |
| fixtures/synthetic/increment-7/office-v1.csv | 65 | `01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d` |
| src/project_local/__init__.py | 78 | `a5b2ea11815c8718ff4eff3478a2e371c9295461e23df9b3eb359abc2c7ad2bd` |
| src/project_local/app.py | 14032 | `e9c443449e1929fd4b909ef77868e5056a9e247ddd6bb8cc2599facd554c0601` |
| src/project_local/client.py | 807 | `d4129a876345de76c37be632f24a02e783f768084ae9fb44b636b0bc3dee1bb6` |
| src/project_local/csv_totals.py | 10958 | `15e3b1ce59ea6b4643001250cf491d0002cede5b9f2a99805af8e04b7bd7e226` |
| src/project_local/desktop.py | 9884 | `59cb5e360af62490601032dac025984ee35fe2f3485dfa7c56458cf4c3880478` |
| src/project_local/desktop_model.py | 7689 | `7eb8c775c6224946fa8a01e26d7ab0175f5c59822dd1bed7df9147bc6a5420f5` |
| src/project_local/procedure.py | 7692 | `7c0e54f5895a754dc145a9dfbdb4ff876b91f298b9453af7c935321ed57b3a24` |
| src/project_local/procedure_desktop.py | 6068 | `1a57efeae58002f7ae1361a525eecd1fbf25e1af306c47f5de29455515bc3b35` |
| src/project_local/receipt_desktop.py | 2951 | `adfdf21040008dd0c444b315f62ebad1cd4df977b97477c8541d1eabcbcf788c` |
| src/project_local/receipts.py | 4506 | `27c172a846d35e4b2173beeb15a9d1b513a1795a3adffa7cdbf4ec14f8c4cc44` |
| INVENTORY.json | 2406 | `5ca5ed61fb8b9da55ab0b7dce7d94ede80e9a5d3f1882b0a9e7e0c7aca150052` |

INVENTORY.json hashes14 payloads and excludes itself to avoid self-reference;
its own hash is separately frozen in START-HERE and this report. ZIP-member
names, count, CRCs and every extracted byte were verified. No databases,
approvals/history, credentials, installed libraries, virtual environments,
executables, Git metadata or prior personal/production content are shipped.
The fixed Python source is unchanged; no application or test changes were made.

## Preparation checks, failures and limits

- Static AST dependency closure: every relative import resolved within the ten
  delivered modules; all external imports are Python standard library. Syntax
  parsed for3.9. Existing Python3.9+ with Tk/SQLite/display is a prerequisite,
  not an instruction to install. Nancy's OS, shell, interpreter, Tk and display
  remain unknown. Frozen Windows PowerShell and macOS/Linux Terminal variants
  use python and python3 respectively; absence/error is a stop, not a fallback.
- A separate extracted `import-check/` copy was checked in Python3.13.2 using
  isolated/no-site/-B mode. It imported the entrypoint **only**: no application
  window, application lifecycle action, calculation, approval or Nancy rehearsal
  was run. Guards recorded0 GUI creations, SQLite opens, network/HTTP calls and
  child launches. Neither import-check nor clean-copy contains .local or state.
  This is author preparation evidence, not Nancy's environment or performance.
- All12 embedded Python snippets in the two-OS written instructions were syntax
  checked. Inventory/extraction identities and empty state were checked. No claim
  is made that shell/GUI commands have executed on Nancy's machine. Her actual
  prerequisite check and attempt begin only after release.
- Initial pre-freeze output-hash assertion caught a typo: the draft's final hex
  digit was6 rather than e. The draft and incomplete copy remain intact at
  `pre-freeze-copy-v1/`, with `preparation-failure.json`. The correct established
  CSV hash was verified against the EXPECTED literal in the delivered test source.
  A fresh clean-copy was created; requirements were not weakened and no archive
  existed at that failed stage. This was not an operator attempt or restart.
- The import audit initially asserted14 Python snippets; the frozen documents
  contain12. The audit assertion was corrected without modifying either frozen
  document. `preparation-checks.json` records that correction and final checks.
  No operator/application repair or coaching occurred.
- `payload-identities.json`, `FINAL-IDENTITIES.json`, import-check stdout/stderr,
  `preservation-before.json` and `preservation-after.json` retain preparation
  provenance. The observation form is blank; it contains no asserted observations.

## Seven checks retained — operator execution still pending

| Contract check | Preparation coverage / remaining evidence |
|---|---|
| 1 | START-HERE and form require Nancy's own identity/role, environment, exact archive/inventory hashes, active intervals and every intervention. Owner-reported eligibility is attributed; Nancy execution remains pending. |
| 2 | Frozen steps1-3 start with empty state and require her procedure decision, supplies request and observed31.50 unapproved draft. No preparation substitution. |
| 3 | Steps4-5 first exercise unapproved reuse, then require Nancy's review of exact bytes/hashes and independent result decision/expiry. Approved status must be observed before restart. No preloaded approvals. |
| 4 | Step6 closes/reopens and explicitly loads status/repeats. It requires same task/hash/bytes, stored count1 and per-action calculator invocations0, plus exclusive BEFORE/AFTER copies and exact byte comparison. |
| 5 | Step4 and steps7-8 require redacted unapproved/denied/revoked blocks without replacement. Alice/Bob selection clearing and result revocation are distinct from procedure revocation. |
| 6 | Instructions and form preserve AI calls unknown, distinguish per-action invocation counts from stored counts and test instrumentation, and exclude human work from receipt timing. No savings or receipt-approval claim. |
| 7 | Preparation preservation passed; Verification must separately review Nancy's retained observations and preservation after her eventual attempt. No independent human reproduction is asserted now. |

## Gates and operator handoff

The reviewed frozen command set starts in START-HERE.md, not an ad hoc chat
walkthrough. It verifies prerequisites and the trusted ZIP hash, rejects occupied
destinations, extracts a clean copy, verifies the full inventory and confirms no
.local. It then routes Nancy to OPERATOR.md and a copied observation form.

Nancy must personally review and decide procedure/result approvals, with their
own future expiries. Expected negative tests are labelled; unexpected blocks,
missing prerequisites, inaccessible controls, uncertainty needing procedural help
or any required intervention mean STOP. Preserve requested help and actual
intervention; do not coach to completion, repair application/instructions or start
a replacement attempt. Frozen docs give exact commands without requiring live
procedural guidance. Owner confirmation of readiness/remaining ledger is a gate,
not a substitute for Nancy's evidence. Waiting is not active time; unknown effort
is not silently zero.

Before any release, Verification and Evidence should review the minimal source
closure, exact payloads, exclusions, freeze identities, commands, approval-state
checkpoints and observation form against the seven unchanged contract checks.
It may perform distinctly labelled preparation checks; it must not impersonate
Nancy. Return any issue for a separate decision rather than weakening criteria.
Application source/schema cannot be repaired under this contract.

## Preservation and time

All **518 protected starting files** remain byte-identical, including **359 prior runtime files**, with0 additions/removals to prior runtime inventories. Both source pins match:

- `docs/architecture/decisions.md`: `024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a`
- `evidence/increment-7/reviewed-evidence.json`: `b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed`

No prior stores, approvals, expiries, artifacts, fences, I4 evidence, conflicts or
historical manifests were changed. Only this new readiness file and ignored I12
preparation artifacts were added. I4 remains closed with limitations/not passed;
independent human reproduction and full-state restore remain unmet.

Active preparation began12:10:57 Toronto on9 November, approximately12:11-12:22
including reporting. Conservatively charge **12 active minutes**, plus3 carried
= **15/120 shared recorded**, at most105 remaining less unrecorded effort.
Checkpoint45 not reached; preparation evidence before90. Nancy's active time is
not zero: it is **not yet performed/unknown**, to be recorded after a future
reviewed release. No new phase allowance. Stop now for Verification and Evidence;
Nancy must not execute yet. No application AI, model metadata, external-service
calls, installations, staging, commits or pushes.
