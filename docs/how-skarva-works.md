# How Skarva works

Last updated: 26 Nov 2026. Written from the code on branch `skarva-dev`. Anything not confirmed in the code is marked INFERENCE; owner-run observations are marked VERIFIED.

## Purpose

Organisations often send every job to the same expensive, remote AI. They do this even when the work has already been done, when normal software could do it, or when privacy rules say the data should not leave. Skarva lets a person ask for work in one familiar chat window without choosing a model. It first checks permission. Then it picks the simplest suitable route: reuse approved work, normal code, or the local AI. It records how each request was handled.

## The layers

```
AnythingLLM (front end: the chat window the person uses)
   |  sends each message to http://host.docker.internal:39271/v1
   v
Skarva runner (back end: listener_router.py)
   |  1. checks permission (only the configured user "alice" is allowed)
   v
Router (orchestration: router.py, fixed rules, no AI)
   |  2. picks a lane and writes one line to the decision log
   v
Lanes
   - Meeting      exact "meeting <name> revision <n>"   -> local Qwen draft, then owner approval and reuse
   - Calculator   plain arithmetic, e.g. "calc 2+2*3"   -> normal code, no AI
   - Local Qwen   everything else                       -> local AI, answer labelled UNCHECKED
   - External     starts with "external:"               -> NOT BUILT: refused, no AI call
   |
   v
Ollama + Qwen 2.5 3B (AI model, on this computer, 127.0.0.1:11434)
```

The runner refuses to connect anywhere except Ollama on this computer. This guard sits inside the Skarva program. It is not a firewall.

## What happens to one message

Every message follows the same first steps. AnythingLLM sends it to the runner. The runner checks that the configured user is allowed before it reads the message. The router then looks at the last message only and picks a lane using fixed rules, in this order: meeting, external, calculator, local Qwen.

**"calc 2+2*3" (calculator lane).** The rule "arithmetic" matches. Python's own expression reader works out the answer. The reply is `CALCULATED (ordinary code, no AI): 2+2*3 = 8`. No AI is used, and neither AI call counter changes. Anything that is not plain arithmetic is refused with a reason, for example `CALC_DIVISION_BY_ZERO` or `CALC_LOOKS_LIKE_A_DATE`.

**"What is the capital of France?" (local Qwen lane).** No other rule matches, so the rule "default-open-local" applies. Skarva first checks the owner's allowance (calls per hour, per day, and an end date). It also checks that the question plus any document fits in the model's window, and refuses rather than cutting the text. It then makes one call to Qwen. The answer comes back starting with `UNCHECKED LOCAL ANSWER (local Qwen 2.5 3B; not verified, may be wrong)`. Qwen is told to say "I don't know" when unsure. When it does, Skarva adds a note that checked or outside answers are not enabled yet. `open_local_calls` goes up by one.

**"meeting planning revision 1" (meeting lane).** The rule "exact-meeting-command" matches. "planning" is a fictional set of meeting notes registered at setup. On the first request, Qwen pulls five facts from the notes. Skarva checks that each fact is an exact quote from the notes, then stores the result as a draft. `model_dispatches` goes up by one. The owner then reads the draft (`review`) and approves those exact bytes (`approve`), with an end date. After that, the same message returns the stored, approved result with no new AI call, so `model_dispatches` does not change.

**"external: ..." (external lane).** The reply is `Blocked: LANE_NOT_ENABLED_EXTERNAL. No model call made; this lane is not enabled yet.`

## How to prove each part

Run these in a second PowerShell window, in the environment's folder. The runner stays open in the first window.

| What to prove | How |
|---|---|
| Which lane and rule each message took, without storing the text | `python scripts\skarva\listener_router.py decisions`. Each line holds time, lane, rule, a fingerprint (SHA-256) and the length. The message text is never stored. |
| Whether AI was used | `python scripts\skarva\listener_router.py stats` before and after a message. `model_dispatches` counts meeting-lane AI calls and `open_local_calls` counts local Qwen calls. A calculation or an approved reuse leaves both unchanged. |
| Local Qwen call details | `python scripts\skarva\listener_router.py open-calls` shows time, length, seconds and outcome, with no text. |
| Permission is checked before anything is read | The first entry in `stats` shows principal `bob`, `source_reads` 0. Live: in a fresh state a message as bob is refused; after `allow-alice` it works. |
| AnythingLLM really depends on Skarva | Press Ctrl+C in the runner window, then send a message in AnythingLLM. VERIFIED 17 Nov (owner screenshot): with the runner not serving, every AnythingLLM message showed "Could not respond to message. Connection error." Restart Skarva and it works again. |
| The address AnythingLLM uses | In AnythingLLM, open the LLM settings. VERIFIED 19 Nov (owner screenshots): Generic OpenAI, base URL `http://host.docker.internal:39271/v1`, model `skarva-meeting-v1`, context window 4096, max tokens 768. In the code, the runner listens only on `127.0.0.1:39271`. |

## What is reused and what never is

- **Meeting results** are reused only after the owner has approved the exact result, and only until the approval ends. `renew-approvals` extends an approval by up to 7 days for the same result bytes. `revoke` stops reuse for good. After that, only a new revision can produce a new result.
- **Local Qwen answers** are never reused. Every question makes a new call, and every answer is labelled UNCHECKED.
- **Calculations** are worked out fresh each time. No AI is involved, so there is nothing to reuse.

## Starting Skarva and the main owner commands

- Start (Window 1, keep it open): `powershell -ExecutionPolicy Bypass -File scripts\skarva\start-skarva.ps1`. Add `-Port 39273` in Development or `-Port 39272` in Testing. It stops if Ollama is not running, if the port is already in use, or if the Qwen model is not the pinned one.
- `preflight`: checks Ollama, the model and its fingerprint.
- `bootstrap`: one-time setup. Registers the fictional meeting notes and approves the workflow.
- `allow-alice`: switches the configured user from the refused test user "bob" to "alice". This can be done once.
- `grant-open <per_hour> <per_day> <end date>`: sets the local Qwen allowance.
- `review` and `approve ...`: the owner reads and approves a meeting draft.
- `renew-approvals <end date>` and `revoke <revision>`: extend or end meeting reuse.
- `stats`, `decisions` and `open-calls`: the proof commands above.

Each one is run as `python scripts\skarva\listener_router.py <command>`.

## Environments

There are three copies of Skarva: Development (port 39273), Testing (port 39272) and Production (port 39271, the only one connected to AnythingLLM). Each has its own state. A change moves only one way, Development to Testing to Production, after the tests pass, and can be rolled back. Details are in `docs/environments.md`.

## Honest limits

- People must type exactly `meeting <name> revision <n>` or start with `external:`. Planned fix: a meeting shortcut in AnythingLLM, and Skarva offering outside AI when Qwen says "I don't know" (after a confidentiality check).
- There is one configured user, with no real logins. AnythingLLM's own users are not checked by Skarva.
- Documents must be about one page or less (4,096-token window) and pinned in AnythingLLM first. Longer ones are refused, not cut.
- The external (OpenAI) route is not built. A fake-provider version exists only on a separate Development branch.
- Synthetic (fictional) data only.
- There is no privacy-isolation claim. AnythingLLM keeps its own copy of the chat history, which Skarva cannot revoke. The three environments share one Ollama.
- The local answers have not been quality-checked.
