# Skarva environments, promotion and rollback

Established 17 November 2026 by the project owner (supervisor Task 3). Evidence labels:
VERIFIED = owner-run output; INFERENCE = not yet tested.

## Environments

| Environment | Location | Git | Rule |
|---|---|---|---|
| Development | `C:\Users\User\SKARVA PROJECT\Project-Local-dev` (Git worktree of the main repo) | branch `skarva-dev` | All changes start here. AI may write here. Own state folder; not connected to AnythingLLM. |
| Demo | `C:\Users\User\Project-Local` + container `skarva-baseline` (127.0.0.1:3002) + host runner on 127.0.0.1:39271 + Ollama `qwen2.5:3b-instruct-q4_K_M` | branch `skarva-demo` | Changes only by promotion. AI reads only. Do not switch this folder to `main` (it hides the Skarva files). |
| Production | Not deployed | — | Defined only. Opens only after: supervisor agreement; a decision on real-data handling (including AnythingLLM's own chat-history copy); the confidential-data test passing (Design S1 1.A). No real data before then. |

Shared, not isolated: Development and Demo use the same Ollama service and the same Git repository database.
No privacy-isolation claim is made for any environment.

## Promotion checklist (Development -> Demo)

1. Change committed on `skarva-dev`; all tests pass in Development.
2. Fingerprints (SHA-256) of changed and key unchanged files recorded.
3. Owner approves the promotion.
4. Demo rollback point exists (Git tag + copies of untracked runner files).
5. In Demo: `git merge --ff-only skarva-dev`; copy changed runner files from `.local\...\host`.
6. All tests pass in Demo; fingerprints match Development.
7. Tag Demo (`demo-<date>-<change>`); live check in AnythingLLM; `stats` shows the expected model-call count.

## Rollback

- Code: `git reset --hard <tag>` in Demo (owner-run, after checking with the auditor), then re-run tests and compare fingerprints.
- Runner files under `.local` (not in Git): restore from `C:\skarva-baseline\evidence-qwen\` backups and compare fingerprints.
- Runtime state (`state-local`, AnythingLLM storage) is NOT covered by Git rollback. Full-state restore remains an open item.

## Record of 17 November 2026 (VERIFIED)

| Step | Result |
|---|---|
| Demo snapshot | `C:\skarva-baseline\evidence-qwen\demo-baseline-2026-11-17.txt`: bridge `4C75B2C3...`, coordinator `782D1D0F...`, meeting_local `EB9055D6...`, listener_local `FDD3D499...`, image `sha256:5461782e...`, model ID `357c53fb659c`, router absent |
| Demo saved in Git | commit `24d6626`, tag `demo-baseline-2026-11-17`, branch `skarva-demo`, 141 files, not pushed |
| Runner backup | `demo-baseline-2026-11-17-listener_local.py`, fingerprint identical |
| Development created | worktree on `skarva-dev` from the tag; bridge fingerprint identical; 44 tests OK |
| Router built in Development | `router.py`, `test_router.py` (commit `d199fab`), `listener_router.py`; bridge unchanged; 44 + 12 tests OK |
| Rollback rehearsal | detached to `demo-baseline-2026-11-17`: router absent, bridge fingerprint identical, 44 tests OK; returned to `skarva-dev`: router present |
| Promotion | fast-forward `24d6626..d199fab` in Demo; 44 + 12 tests OK; runner fingerprint `001E4A48...`; tag `demo-2026-11-17-router` |
| Live check (AnythingLLM) | 5 messages routed: ORDINARY, OPEN_LOCAL, EXTERNAL, OPEN_LOCAL (free text mentioning the command), GOVERNED; log stores hash and length only; `model_dispatches` stayed 1 |
| Approvals renewed | reuse first refused with `EXPIRED_OR_INVALID_APPROVAL` (workflow approval had a 2-hour life from setup); owner renewed workflow and result approvals by command until 2026-11-19T04:59Z; approved reuse returned with no new model call |

Known limit: a date such as `2026-11-17` is classified as arithmetic; the calculator stage must reject it.
