# Increment 7 implementation record — 3 November 2026

Implementation and Integration owns this bounded assignment. Verification and
owner acceptance are separate. Read the five frozen checks in the
[contract](../../docs/architecture/build-increment-7.md).

Before coding: local HEAD matched delivered baseline
`8f00163761dcf0913aa5ac80e2bc1470cd3ff05b`. Existing decision/status edits and
untracked contract are owner context; preserve their current bytes. The ignored
I7 before.json records 302 input-file hashes including prior stores/evidence.
App SHA-256 starts e9c44344; CSV adapter b636d16b; desktop e27b9a23; desktop model
02145f5f. No remote check.

Fixed procedure csv-totals / revision 1: reuse accepted Decimal validation and
calculation for Alice only, purpose csv-totals-review, existing CSV policy.
Registered supplies-v1 (existing, total 31.50) and office-v1 (new fictional
fixture, total 30.50; SHA-256
01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d).
I7-only SQLite schema and desktop; no old-store migration. Explicit procedure
review confirms the full manifest digest and a future expiry. Requests check
permission, then prior result reuse, then procedure eligibility at new-run
admission. Result review/approval/reuse retains existing byte checks. Procedure
revocation does not modify result records. Edits limited to authorized source,
test, new fixture and this report. Stop at contract boundaries.

Started approximately 20:14 Toronto; carry 5/120 shared minutes. Checkpoint 60,
initial evidence target 90, hard stop 120. Zero external/model calls.

## Author results — ready for Verification

| Contract check | Executed result |
|---|---|
| 1 | Office request without approval blocked without a store open, source read or calculation. Bob blocked on all 11 backend routes before store or content access. |
| 2 | The same validator and Decimal calculator produced 31.50 for supplies and exact office lines 9.00, 4.50 and 17.00, totaling 30.50. Office provenance matches the registered input digest and reviewed procedure identity, revision and manifest digest. |
| 3 | Procedure approval and the supplies result approval did not approve the office draft. Both request and repeat blocked before office result approval, with the calculation count still 2 across both inputs. After separate exact-byte approval and reopening, both reuse routes returned identical office bytes, unchanged SQLite bytes and zero additional calculation. |
| 4 | Expired, revoked and stored-manifest mismatch each blocked a new office run before a source read. The supplies approval record was byte-identical and eligible reuse occurred without consulting procedure status. Changed current context, expired result approval and tampered result bytes independently blocked reuse. No fallback calculation. |
| 5 | An actual mapped Tk window displayed a blocked request, separate reviewed procedure approval dialog/status, result draft awaiting review, result approved and reused. The author test used widget automation and **SIMULATED procedure and result approvals**. It was not an owner walkthrough. |

The first focused run (6 tests) failed one mapped-window case: automation closed
the dialog during Tk placement. The retest waits for the dialog's Map event.
Preserved `focused-first.txt` and `affected-retest.txt` in ignored I7 state.
Final run: **89 passed, zero failures/errors**: I2 19, I3 26, I5 23, I6 15, I7 6.
The legacy test sources were unchanged; the harness redirected their disposable
roots to I7, including the two actual I5 child-process interruptions and their
captures. The six outer external/model guards recorded zero calls; I7 per-test
guards also recorded zero. The harness and I5 child wrapper are retained locally.

Preservation: **299 protected files byte-identical**, including **188 historical
runtime files**, with no additions/removals in the historical runtime inventory.
Only three original source paths changed: CSV adapter extension points, desktop
frame access and desktop adapter configuration. Exact source for `validate` and
`calculate` matches the delivered baseline. Prior stores, approvals, expiries,
fixtures, evidence, status, decisions and contract are unchanged. No prior-store
migration. See ignored I7 `before.json` and `preservation-after.json` for full
hashes, final source identities and inventory. Owner I7 desktop state is absent.
No external calls, installations, staging, commits or pushes.

New-run admission and the existing in-flight reservation share a SQLite write
transaction. Procedure validity is checked at admission; revocation prevents
later admissions and does not cancel admitted work. Result context includes the
current procedure definition, independent of whether the separate procedure
approval is still valid. Local synthetic profile selection remains a trusted
operator convention. Mapped-window testing was on Windows only; independent
human reproduction, comprehensive accessibility and broader recovery were not
tested. I4 stays closed with limitations.

## Owner walkthrough and Verification handoff

From PowerShell in the project root, run:

```powershell
python -B -m src.project_local.procedure_desktop
```

1. Select Alice and `office-v1`; Request totals should block before procedure
   approval. Bob must see no protected content.
2. As Alice, open **Review / approve procedure** and inspect the fixed operation,
   revision, policy, input identities and manifest hash. Only if you personally
   approve, supply a future timezone-aware ISO expiry, type
   `I reviewed and approve this procedure` and click **Approve reviewed procedure**.
   For a candidate expiry, PowerShell can display
   `(Get-Date).ToUniversalTime().AddHours(24).ToString("o")`.
3. Request and review supplies (31.50), then office (30.50). Each begins as a
   draft. For any output you decide to approve, inspect source, draft and hashes;
   use the result checkbox, exact phrase `I reviewed and approve these exact bytes`,
   its own future expiry, and **Approve reviewed bytes**. Office repeat before
   that separate approval must block. After approval, **Repeat approved** should
   display identical bytes and an unchanged stored calculation count. Closing
   and reopening runs no action; select the input and explicitly load status.
4. To check procedure revocation against both branches, use **Revoke procedure**
   after approving one result but before requesting the other input. Reuse of
   the eligible result still works; a fresh calculation on the other input
   blocks. This branch can be checked before step 3's office calculation;
   any later procedure reapproval must be deliberate and reviewed again.

Verification: inspect the five mappings, preserved failed and passing logs, and
preservation report; if replaying the six I7 checks, run
`python -B -m unittest discover -s tests/project_local -p test_procedure.py -v`
from project root with existing Tk. This creates disposable I7 fixtures and
SIMULATED approvals only. Do not infer owner approval or acceptance from tests.

Active work approximately 20:14–20:21 Toronto on 3 November. Charge **8 minutes**
conservatively including reporting, plus **5 carried = 13/120 shared charged**.
At most 107 remain less unrecorded effort. Initial evidence before 90; checkpoint
60 not reached. Stop at implementation completion, before delivery or acceptance.
