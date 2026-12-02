# Skarva environments, promotion and rollback

Established 17 November 2026 by the project owner (supervisor Task 3). Last updated 2 December 2026. Evidence labels:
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

> **Rule added 2 December 2026 (owner).** Always start Production in a **new** PowerShell window. On 2 Dec Production was
> started by mistake in a window that still had `SKARVA_EXTERNAL=fake` from Development (the fake provider is in-process;
> nothing left the computer). Since commit `b0f4d8a` the runner refuses to start with that setting outside the Development
> and Testing folders (`EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY`), VERIFIED live in Production on 2 Dec.

## Record of promotions to Production, 19 Nov to 2 Dec 2026 (VERIFIED)

Times are UTC, from the Git reflog. Every promotion was a fast-forward, with the runner test suite passing in Testing and Production before the tag.

| Date (UTC) | Production commit | Tag | Change | Tests in Production |
|---|---|---|---|---|
| 20 Nov 02:31 | `d64665b` | `demo-2026-11-19-batch` | Batch of runner fixes (promoted from Development before Testing existed) | not recorded here |
| 20 Nov 02:52 | `1b4c896` | `demo-2026-11-19-revoke` | `renew-approvals`, `revoke`; acceptance test 2 met in Development (revision 2) | 88 OK |
| 25 Nov 22:56 | `f477718` | `demo-2026-11-25-environments-doc` | Environments doc (Testing created) | 88 OK |
| 26 Nov 00:18 | `27e2538` | `demo-2026-11-25-build-plan` | Build plan | 88 OK |
| 26 Nov 00:57 | `21e892b` | `demo-2026-11-25-how-skarva-works` | How Skarva works | 88 OK |
| 28 Nov 19:31 | `f813183` | `demo-2026-11-28-abandon-stuck` | `abandon-stuck` (restart work) | see deviation below |
| 30 Nov 18:59 | `45b9aac` | `demo-2026-11-30-skarva-v1` | Model `skarva-v1`, plain meeting phrases, plus the Development work since 25 Nov (including the fake outside-AI route, off in Production) | 149 OK |
| 30 Nov 23:35 | `f050d1b` | `demo-2026-11-30-research` | Research reuse; Wishplay record registered and approved in Production | 207 OK |
| 2 Dec 08:24 | `b0f4d8a` | `demo-2026-12-02-confidentiality` | Routing policy, confidentiality check, start guard; Production policy file added | 262 OK |
| 2 Dec 09:01 | `0ed7b61` | `demo-2026-12-02-public-prompt` | Owner-approved public prompt for `skarva-public`; Public research workspace | 270 OK |

**Deviation, 28 Nov 2026.** A cherry-pick of the restart work onto Testing conflicted and was aborted. The Testing-ready version
(`f813183`, branch `abandon-stuck-for-test`) was made inside the Testing folder, not in Development, then fast-forwarded into
`skarva-test` and Production. On 30 Nov `skarva-demo` was merged back into `skarva-dev` (merge commit `45b9aac`) so later
promotions are fast-forwards again. No code was lost; the rule "changes start in Development" was broken once and is recorded here.

**Runtime state changed in Production on purpose** (not in Git): Qwen allowance 30/h, 100/day until 2026-12-31; meeting approval
renewed to 2026-12-07T04:59Z; Wishplay research record `bcc7e929...` approved (review by 2027-02-28); `routing-policy.json`
(summary/math `local_only`, general question/research `ask_first`); approved public prompt `ba35b60a...` (27 bytes).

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
