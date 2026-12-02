# How Skarva works

Last updated: 2 Dec 2026 (Production commit `0ed7b61`, tag `demo-2026-12-02-public-prompt`). Written from the code. Owner-run observations are marked VERIFIED; anything not tested is marked INFERENCE.

## Purpose

Organisations often send every job to the same expensive, remote AI. They do this even when the work has already been done, when normal software could do it, or when privacy rules say the data should not leave. Skarva lets a person ask for work in one familiar chat window without choosing a model. It first checks permission and confidentiality. Then it picks the cheapest suitable route: reuse approved work, normal code, the local AI, and only when allowed, outside AI. It records how each request was handled, without storing the text.

## The layers

```
AnythingLLM (front end: the chat window)
   |  workspace "My Workspace"     -> model skarva-v1     (confidential)
   |  workspace "Public research"  -> model skarva-public (public, if nothing else blocks)
   |  sends each message to http://host.docker.internal:39271/v1
   v
Skarva runner (listener_router.py)
   |  1. permission: only the configured user "alice"
   |  2. confidentiality class (confidentiality.py, fixed rules, no AI)
   |  3. routing policy (routing-policy.json, owner-edited)
   v
Router (router.py, fixed rules, no AI): picks a lane, writes one log line
   - Meeting     "summarise meeting planning" or "meeting planning revision 1" -> approved reuse, else local Qwen draft
   - Research    "research <topic>"                                            -> approved record reused, no AI call
   - Calculator  plain arithmetic, e.g. "2+3"                                  -> normal code, no AI
   - Local Qwen  everything else                                               -> local AI, labelled UNCHECKED
   - Outside AI  only Public requests the policy allows                        -> FAKE provider in Development/Testing; OFF in Production
   v
Ollama + Qwen 2.5 3B (on this computer, 127.0.0.1:11434)
```

The runner refuses to connect anywhere except Ollama on this computer. This guard is inside the Skarva program; it is not a firewall.

## The order of checks (cheapest first)

1. **Permission.** The configured user must be allowed before anything is read.
2. **Confidentiality class.** Every request is **confidential by default**. It is public only if all of these hold:
   - the model name is `skarva-public` (the Public research workspace);
   - any system message is exactly the owner-approved prompt (`approve-public-prompt`), so pinned documents or extra context make it confidential;
   - the whole conversation passes the tripwire: no words such as confidential, private, patient, resident or "do not share"; no name from the fictional roster; no phone, email, date-of-birth or health-card pattern.
   The tripwire can only block, never allow. Any error means confidential.
3. **Routing policy.** One setting per task (summary, math, general question, research): `local_only`, `ask_first` (offer outside AI with a one-time owner code) or `external`. Confidential forces `local_only`. A missing or broken file means `local_only` for everything. `external` without a code works only with the fake provider; a real provider always needs the owner code.
4. **Reuse before AI.** Approved meeting results and approved research records are returned with no AI call.
5. **Normal code** (calculator) before AI.
6. **Local Qwen**, with an owner allowance (calls per hour and per day).
7. **Outside AI** only when all the above allow it, within an hourly and daily allowance and a 6,000-byte cap. Only the single question is sent.

## What is reused and what never is

- **Meeting results:** reused only after the owner approves the exact result, until the approval ends (renew up to 7 days at a time). `revoke` stops reuse for good.
- **Research records:** reused only when approved and before their review date (default 90 days, maximum 180). A stale record is never shown; it triggers an update offer. Revoked records are never shown or renewed. New research from outside AI is saved as a draft and reused only after owner approval.
- **Local Qwen answers:** never reused; every answer is labelled UNCHECKED.
- **Calculations:** worked out fresh; no AI involved.

## How to prove each part

Run in a second PowerShell window, in the environment's folder, as `python scripts\skarva\listener_router.py <command>`.

| What to prove | How |
|---|---|
| Lane, class and rule for each message, without the text | `decisions`: time, lane, rule, task, setting, class, rule codes, SHA-256 and length. System messages: only their SHA-256 and length. |
| Whether AI was used | `stats` before and after: `model_dispatches` (meeting AI), `open_local_calls` (Qwen), `external_fake_calls` (outside, fake). |
| The policy in force | `policy` |
| Research records | `research-records`, `review-research <id>` |
| Outside calls | `external-calls` (hashes and sizes only) |
| AnythingLLM depends on Skarva | Stop the runner: AnythingLLM shows "Connection error" (VERIFIED 17 Nov). |
| AnythingLLM's own helpers are local | Settings: embedder = AnythingLLM Embedder, vector database = LanceDB, transcription = built-in Whisper, telemetry off, agent web search and scraping off (VERIFIED 2 Dec, screenshots in `evidence\`). |

## Starting Skarva and the main owner commands

- **Start** (Window 1, keep open): `powershell -ExecutionPolicy Bypass -File scripts\skarva\start-skarva.ps1` (add `-Port 39273` in Development, `-Port 39272` in Testing). It stops if Ollama is not running, the port is in use, or the model is not the pinned one.
- **Start guard:** `SKARVA_EXTERNAL=fake` is accepted only in the Development and Testing folders. In Production the runner refuses to start (VERIFIED 2 Dec). **Always start Production in a fresh PowerShell window.**
- Setup: `preflight`, `bootstrap`, `allow-alice`.
- Allowances: `grant-open <per_hour> <per_day> <end>`, `grant-external <per_hour> <per_day> <end>`.
- Meetings: `review`, `approve ...`, `renew-approvals <end> [revision]`, `revoke <revision>`, `abandon-stuck <revision>` (closes an unfinished attempt after a stop).
- Research: `register-research <file>`, `approve-research <id> <hash> [review date]`, `renew-research`, `revoke-research`. (`seed-research-fixtures` is Development/Testing only.)
- Confidentiality: `approve-public-prompt <file>`, `revoke-public-prompt`.
- Proof: `stats`, `decisions`, `open-calls`, `external-calls`, `policy`.

## Environments

Development (port 39273), Testing (39272) and Production (39271, the only one connected to AnythingLLM). Each has its own state. Changes move one way, Development to Testing to Production, after tests pass, with a tag at each Production change. Details: `docs/environments.md`.

## Honest limits

- Outside AI is **off in Production**. Real OpenAI is not connected; it waits for the supervisor's key and a Testing check with the owner code.
- Confidentiality is a rule-based check on fictional data. It over-blocks by design (for example any full date). It is not proof of privacy, and names in an unknown spelling are not caught.
- **Do not use the browser microphone in AnythingLLM:** "System native" speech-to-text in Chrome sends audio to Google.
- One configured user, no real logins. AnythingLLM keeps its own chat history, which Skarva cannot revoke.
- Documents must be about one page or less (4,096-token window). Longer ones are refused, not cut.
- Stopping during a Qwen call: Ctrl+C waits for Qwen to finish (about 23 s, INFERENCE); AnythingLLM's Stop button is not detected. Nothing is stored for a stopped request; the owner clears it with `abandon-stuck`.
- Research topics match exactly (no fuzzy search), by design.
- Synthetic (fictional) data only. The three environments share one Ollama.
