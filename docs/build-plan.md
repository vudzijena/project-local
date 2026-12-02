# Skarva build plan

Last updated: 2 Dec 2026 (Production commit `0ed7b61`). Earlier version: 25 Nov 2026.

## Goal

People in an organisation use the same expensive, remote AI for every job, even when the work has already been done, normal software could do it, or privacy rules say the data should not leave. Skarva lets a user ask for work in one familiar place without choosing a model, and picks the cheapest suitable route (reuse, normal software, local AI, or approved outside AI) without lowering the quality of the result.

## The 12 build stages (Design Section 3, 6.5)

| # | Stage | Status | Date | Proof |
|---|---|---|---|---|
| 1 | Install Ollama, test a local model | Done | 29 Oct | Commit `54024cb`; `evidence/build/increment-1/acceptance-2026-10-29.md` |
| 2 | Skarva API | Done | 15 Nov | Tag `demo-baseline-2026-11-17` |
| 3 | Normal (non-AI) processing | Done | 18 Nov | Tag `demo-2026-11-18-calc` (calculator) |
| 4 | Skarva connected to Ollama | Done | 17 Nov | Tag `demo-2026-11-17-open-local` |
| 5 | SQLite storage | Done | 17 Nov (meetings), 30 Nov (research) | `coordinator.sqlite3`, `research.sqlite3` (state, not in Git) |
| 6 | Reuse of earlier work | Done | 19 Nov (meetings), 30 Nov (research) | Tags `demo-2026-11-19-revoke`, `demo-2026-11-30-research` |
| 7 | Organisation and privacy rules | Done (rule-based, fictional data) | 2 Dec | Tags `demo-2026-12-02-confidentiality`, `demo-2026-12-02-public-prompt`; acceptance test 1 met |
| 8 | Outside AI (OpenAI) | Partly: fake provider in Development/Testing; off in Production; real OpenAI waits for the supervisor's key | 27 Nov to 2 Dec | `chat-briefs\confidentiality-live-check-2026-12-02.md` |
| 9 | Routes combined | Done | 17 Nov, extended 2 Dec (routing policy) | Tags `demo-2026-11-17-router`, `demo-2026-12-02-confidentiality` |
| 10 | Fallback and logging | Done: decision log (codes and hashes only); "I don't know" offers outside AI where the policy allows | 17 Nov to 2 Dec | Routing policy live check 2 Dec |
| 11 | User interface (AnythingLLM) | Done | 15 Nov; `skarva-v1` 30 Nov; Public research workspace 2 Dec | Tags `demo-2026-11-30-skarva-v1`, `demo-2026-12-02-public-prompt` |
| 12 | Wishplay test cases | Done (fictional data) | 19 Nov (meeting), 30 Nov (research) | Wishplay research record reused in AnythingLLM with no AI call |

## Acceptance tests (Design S1 1.A)

| # | Test | Status | Evidence |
|---|---|---|---|
| 1 | Confidential request makes zero outside calls | Met (2 Dec) | `chat-briefs\confidentiality-live-check-2026-12-02.md`; `evidence\test1-anythingllm-*.png` |
| 2 | Revoked work not reused | Met (19 Nov meetings; 30 Nov research) | `evidence\research-reuse-2026-11-30.txt` |
| 3 | Restart without duplicate work | Met by owner rule (2 Dec): an unfinished attempt is final, cleared with `abandon-stuck`; resume not built | `evidence\acceptance-test-6-scores-2026-12-02.txt` |
| 4 | Cancellation stops the worker | Partly: nothing stored; Ctrl+C waits for Qwen; AnythingLLM Stop not detected | `chat-briefs\expected-outcomes-restart-cancel-quality.md` |
| 5 | Limited allowance blocks outside calls | Met (2 Dec, hourly limit refused two calls) | `chat-briefs\confidentiality-live-check-2026-12-02.md`, section 3 |
| 6 | Quality against a predeclared rubric | Met: 9/10, "I don't know" 3/3 (rerun 2 Dec) | `evidence\acceptance-test-6-quality-rerun-2026-12-02.txt` |

## Choices that changed from the Design

- Outside AI: OpenAI replaces AWS Bedrock (Blue Audit decision, 2 Oct).
- User interface: AnythingLLM replaces Open WebUI.
- Skarva API: Python's standard library web server, not FastAPI.
- Research memory: a small SQLite table with exact topic keys, not semantic search (Design S2 4.A allows this for the first fixture).
- Confidentiality: "confidential unless allowed" by workspace model name, an owner-approved prompt and a block-only tripwire; no AI decides and nothing is anonymised (Design S1 1.B, S2 4.B). Presidio deferred.

## Extra work the supervisor asked for

| Item | Status |
|---|---|
| Development, Testing and Production with promotion and rollback | Done 25 Nov; used for every change since. `docs/environments.md` |
| Readable documentation | Done; updated 2 Dec (`docs/how-skarva-works.md`, this file) |
| Routing rules switchable per task (1 Dec) | Done 2 Dec |
| Research how to decide what is confidential, then build it (1 Dec) | Done 2 Dec (`chat-briefs\confidential-check-options-2026-12-01.md`) |
| Install on the supervisor's Mac or a virtual PC | Not done; after the demo. Windows guide: `docs/install-skarva.md` |
| Use Skarva for everyday project work | Not done; after the demo |

## Deferred, and why

- Biography flow: deferred to finish and test the meeting flow first.
- Real logins and more than one user: one trusted operator is the semester limit (Design S1 1.B).
- Long documents: the local model reads about one page; Skarva refuses rather than cutting.
- Real OpenAI calls: only after the supervisor's key, in Testing first, always with the owner code.
- Resume after a stop: not built; the owner rule for test 3 applies.

## Next steps

| Date | Step |
|---|---|
| 2 Dec | Meeting shortcut in AnythingLLM (slash command / suggested message) |
| 2 Dec | Video to the supervisor covering everything since the last recordings |
| 4 Dec | Report; supervisor call |
| 6 or 7 Dec | Renew the meeting approval (expires 6 Dec, 11:59 pm Toronto) |
| 7 Dec | Demo |
| After the demo | Install for the supervisor; daily use with a tally; real OpenAI if approved |

## Limits

- Synthetic (fictional) data only. No real patient or business data.
- One configured user ("alice").
- Local AI answers are labelled UNCHECKED.
- No claim of privacy isolation, cost savings or readiness for real data.
