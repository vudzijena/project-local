# Skarva build plan

Last updated: 25 Nov 2026 (by hand, by the project owner)

## Goal

People in an organisation use the same expensive, remote AI for every job, even when the work has already been done, normal software could do it, or privacy rules say the data should not leave. Skarva lets a user ask for work in one familiar place without choosing a model, and picks the cheapest suitable route (reuse, normal software, local AI, or approved outside AI) without lowering the quality of the result.

## The 12 build stages (Design Section 3, 6.5)

| # | Stage | Status | Date | Proof |
|---|---|---|---|---|
| 1 | Install Ollama, test a local model | Done | 29 Oct | Commit `54024cb`; `evidence/build/increment-1/acceptance-2026-10-29.md` |
| 2 | Skarva API | Done | 15 Nov | `evidence/realignment/anythingllm-integration-1/owner-interim-2026-11-15/`; tag `demo-baseline-2026-11-17` |
| 3 | Normal (non-AI) processing | Done | 18 Nov | Tag `demo-2026-11-18-calc` (calculator); commit `5db08e8` (CSV totals, 30 Oct) |
| 4 | Skarva connected to Ollama | Done | 17 Nov | Tag `demo-2026-11-17-open-local` |
| 5 | SQLite storage | Done | 17 Nov | `src/project_local/meeting_coordinator.py` (tag `demo-baseline-2026-11-17`) + `state-local\coordinator.sqlite3` (not in Git) |
| 6 | Reuse of earlier work | Partly: meetings yes, research no | 17-19 Nov | Tags `demo-2026-11-17-router`, `demo-2026-11-19-revoke` |
| 7 | Organisation and privacy rules | Not done | - | Acceptance test 1 (confidential, zero external calls) not run |
| 8 | Outside AI (OpenAI) | Not done | - | Fake-provider version only, in Development, not promoted: branch `skarva-dev-external`, commit `50f8e3c` (23 Nov) |
| 9 | Routes combined | Done | 17 Nov | Tag `demo-2026-11-17-router` |
| 10 | Fallback and logging | Partly: logging yes, escalation no | 17-19 Nov | Tags `demo-2026-11-17-router`, `demo-2026-11-19-batch` |
| 11 | User interface (AnythingLLM) | Done | 15 Nov | `evidence/realignment/anythingllm-integration-1/owner-interim-2026-11-15/` |
| 12 | Wishplay test cases | Partly: meeting only | 19 Nov | Tag `demo-2026-11-19-revoke`; acceptance test 2 met (meeting path only; research path not built) |

## Choices that changed from the Design

- Outside AI: OpenAI replaces AWS Bedrock (Blue Audit decision, 2 Oct).
- User interface: AnythingLLM replaces Open WebUI.
- Skarva API: built with Python's standard library web server, not FastAPI.

## Extra work David asked for

| Item | Status |
|---|---|
| Development, Testing and Production environments, with promotion and rollback | Done 25 Nov. See `docs/environments.md`; tag `demo-2026-11-25-environments-doc` |
| Readable documentation (this file and `docs/how-skarva-works.md`) | In progress, due 27 Nov |
| Install on David's Mac or a virtual PC | Not done. Windows install guide tested on a fresh folder (18 Nov, `docs/install-skarva.md`) |
| Use Skarva for my own everyday project work | Not done |

## Deferred, and why

- Biography flow: deferred so the meeting flow could be finished and tested first; awaiting David's confirmation.
- Real logins and more than one user: one configured user is the accepted limit for this semester (Design S1 1.B: one trusted operator for the semester MVP).
- Long documents: the local model reads about one page (4,096-token window); splitting into pieces needs several slow calls on this CPU; Skarva refuses rather than silently cutting.
- Real OpenAI calls: only after approval of the provider, budget and data rules. Fake-provider tests come first.

## Next steps to the 29 Nov freeze

| Date | Step |
|---|---|
| 27 Nov | External route with fake provider (stages 7-8) |
| 28 Nov | Offer outside AI when Qwen says "I don't know"; meeting shortcut; rename model to `skarva-v1` |
| 28 Nov | Restart and cancellation (acceptance tests 3-4) |
| 28 Nov | Quality check against a predeclared rubric (acceptance test 6) |
| 29 Nov | Research reuse: current / outdated / new (first to cut) |
| After freeze | Install for David's Mac or a virtual PC |

## Dates

- Freeze: 29 Nov 2026
- Report: 4 Dec 2026
- Demo: 7 Dec 2026

## Limits

- Synthetic (fictional) data only. No real patient or business data.
- One configured user ("alice").
- Local AI answers are labelled UNCHECKED; nobody has checked their quality.
- No claim of privacy isolation, cost savings or readiness for real data.
