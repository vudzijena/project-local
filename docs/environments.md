# Skarva environments, promotion and rollback

Established 17 November 2026 by the project owner (supervisor Task 3). Evidence labels:
VERIFIED = owner-run output; INFERENCE = not yet tested.

> **Correction, 25 November 2026 (owner).** The environment called "Demo" below and in earlier records is
> now called **Production**. The not-yet-deployed environment previously called "Production" is now called
> **Real-data production**. A separate **Testing** environment was added on 25 Nov 2026. Nothing in the
> earlier records or in Git history was rewritten: the "Record of 17 November 2026" keeps its original wording,
> and the Git branch `skarva-demo` and the tags `demo-*` keep their names.

## Environments

| Environment | Location | Git | Rule |
|---|---|---|---|
| Development | `C:\Users\User\SKARVA PROJECT\Project-Local-dev` (Git worktree of the main repo) + runner on 127.0.0.1:39273 | branch `skarva-dev` | All changes start here. AI may write here. Own state folder; not connected to AnythingLLM. |
| Testing | `C:\Users\User\SKARVA PROJECT\Project-Local-test` (Git worktree) + runner on 127.0.0.1:39272 | branch `skarva-test` | Changes only by promotion from Development. AI reads only. Own state folder; not connected to AnythingLLM. All tests and a live check must pass here before Production. |
| Production (was "Demo") | `C:\Users\User\Project-Local` + container `skarva-baseline` (127.0.0.1:3002) + host runner on 127.0.0.1:39271 + Ollama `qwen2.5:3b-instruct-q4_K_M` | branch `skarva-demo` (name kept) | Changes only by promotion from Testing. AI reads only. Do not switch this folder to `main` (it hides the Skarva files). Fictional data only. |
| Real-data production (was "Production") | Not deployed | — | Defined only. Opens only after: supervisor agreement; a decision on real-data handling (including AnythingLLM's own chat-history copy); the confidential-data test passing (Design S1 1.A). No real data before then. |

Shared, not isolated: Development, Testing and Production use the same Ollama service and the same Git repository database.
No privacy-isolation claim is made for any environment.

## Promotion path: Development -> Testing -> Production

1. Change committed on `skarva-dev`; all tests pass in Development.
2. Fingerprints (SHA-256) of changed and key unchanged files recorded.
3. Owner approves the promotion to Testing.
4. In Testing: `git merge --ff-only skarva-dev`; all tests pass; fingerprints match Development; live check on port 39272 (`stats` shows the expected model-call count).
5. Owner approves the promotion to Production.
6. Production rollback point exists (Git tag on the current commit + copies of any untracked runner files).
7. In Production: `git merge --ff-only skarva-test`; all tests pass; fingerprints match Testing.
8. Tag Production (`demo-<date>-<change>`, prefix kept for continuity); live check in AnythingLLM; `stats` shows the expected model-call count; push branch and tag.

## Rollback

- Code: `git reset --hard <previous tag>` in the environment being rolled back (owner-run, after checking with the auditor), then re-run tests and compare fingerprints. Roll back Testing the same way if it holds the same change.
- Runner files under `.local` (not in Git): restore from `C:\skarva-baseline\evidence-qwen\` backups and compare fingerprints.
- Runtime state (`state-local`, AnythingLLM storage) is NOT covered by Git rollback. Full-state restore remains an open item.

## Record of 25 November 2026: Testing environment created (VERIFIED)

| Step | Result |
|---|---|
| Starting point | Production clean on `skarva-demo` at `1b4c896` = tag `demo-2026-11-19-revoke` |
| Testing created | `git worktree add -b skarva-test "C:\Users\User\SKARVA PROJECT\Project-Local-test" demo-2026-11-19-revoke`; HEAD `1b4c896`; no `.local` before setup |
| Tests | 88 tests OK (anythingllm_integration, router, open_local, ordinary, runner_limits, runner_commands) |
| Preflight | `qwen2.5:3b-instruct-q4_K_M`, digest `357c53fb659c...`, Ollama 0.40.4 |
| Own state | bootstrap, allow-alice, grant-open (30/h, 100/day, until 2026-11-28T22:34Z) in Testing's own `state-local` |
| Live check (port 39272) | `calc 2+2*3` = 8 (no AI); "capital of France" answered Paris by local Qwen (10.1 s); `model_dispatches` 0, `open_local_calls` 1 |
| Fingerprint | `scripts\skarva\listener_router.py` `2A75B3CD...` identical in Testing and Production |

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
