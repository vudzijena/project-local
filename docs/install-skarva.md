# Install and start Skarva from a clean clone (Windows, one computer)

Status: draft 18 Nov 2026, Development (`skarva-dev`). Tested on a fresh folder: see "Record" at the end.
Scope: local Qwen answers (UNCHECKED) and calculations (no AI) through the Skarva runner.
Synthetic / non-confidential use only. No privacy-isolation claim. One operator.

## 1. Prerequisites

| Item | Version used | Check |
|---|---|---|
| Windows PowerShell | 5.1 | `$PSVersionTable.PSVersion` |
| Git | any recent | `git --version` |
| Python on PATH | 3.13.2 (3.11 or newer needed for the tests) | `python --version` |
| Ollama, running | 0.40.4 | `ollama --version` |
| Model | `qwen2.5:3b-instruct-q4_K_M`, digest `357c53fb659c...` | `ollama list` |

If the model is missing: `ollama pull qwen2.5:3b-instruct-q4_K_M`.
Skarva refuses to start if the model digest is not the pinned one.

## 2. Get the code

```powershell
git clone --branch <branch> <repository> "<folder>"
Set-Location "<folder>"
```

The runner files are in `scripts\skarva\`. Runtime state is created later in
`.local\project-local\skarva-development\anythingllm-integration-1\state-local` (ignored by Git).

## 3. Check the install

```powershell
python -m unittest tests.project_local.test_anythingllm_integration tests.project_local.test_router tests.project_local.test_open_local tests.project_local.test_ordinary
python scripts\skarva\listener_router.py preflight
```

Expected: `Ran 72 tests` and `OK`; preflight prints the model name and digest `357c53fb...`.

## 4. One-time setup of a new state folder

```powershell
python scripts\skarva\listener_router.py bootstrap
python scripts\skarva\listener_router.py allow-alice
$expiry = (Get-Date).ToUniversalTime().AddDays(3).ToString("yyyy-MM-ddTHH:mm:ss+00:00")
python scripts\skarva\listener_router.py grant-open 30 100 $expiry
```

- `bootstrap` can run only once per state folder (a second run prints `STOP: bootstrap consumed`).
- `allow-alice` sets the single configured operator. It is a configuration, not a login.
- `grant-open` is the owner's allowance for local Qwen calls (here 30 per hour, 100 per day, for 3 days).
  When it expires, answers are blocked with `OPEN_LOCAL_ALLOWANCE_EXPIRED`; run `grant-open` again.

## 5. Start Skarva

```powershell
powershell -ExecutionPolicy Bypass -File scripts\skarva\start-skarva.ps1 -Port <port>
```

Wait for `LISTENING on 127.0.0.1:<port>`. Keep the window open; Ctrl+C stops Skarva.
Port 39271 is the Demo port; use another port (for example 39274) for any second copy.

## 6. Check it answers (second PowerShell window)

```powershell
$port = <port>
function Ask($text) {
  $body = @{ model = 'skarva'; messages = @(@{ role = 'user'; content = $text }) } | ConvertTo-Json -Depth 4
  $r = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:$port/v1/chat/completions" -ContentType 'application/json' -Body $body
  "$($r.skarva.lane) / $($r.skarva.status): $($r.choices[0].message.content)"
}
Ask 'calc 2+2*3'
Ask 'What is the capital of France?'
python scripts\skarva\listener_router.py stats
```

Expected: `ORDINARY / calculated: CALCULATED (ordinary code, no AI): 2+2*3 = 8`; `OPEN_LOCAL / unchecked: UNCHECKED LOCAL ANSWER ... Paris ...`
(CPU answer may take up to a minute); `stats` shows `open_local_calls` 1.

## 7. Connect AnythingLLM (not covered yet)

The Demo uses AnythingLLM v1.18.0 (container `skarva-baseline`) with a Generic OpenAI connection to the
runner on port 39271. How a second user connects is pending the supervisor's decision on access.

## Limits

- The governed meeting lane needs further owner steps (meeting run, review, approve); not covered here.
- Open-local answers are not verified. Logs store hashes and lengths, not text; short questions can still
  be guessed from unsalted hashes.
- Runtime state is not covered by Git rollback.

## Record

18 Nov 2026, owner-run (VERIFIED), guide as tested `3278F2DF...`:
- Fresh clone of `skarva-dev` at `1a3b92d` into `C:\Users\User\SKARVA PROJECT\install-test-2026-11-18`; no `.local` before setup.
- Fingerprints: `listener_router.py` `47BB8A7E...`; `start-skarva.ps1` `5053F5FA...` (CRLF checkout; same content as `6ED2F6F2...` with LF).
- Python 3.13.2, Ollama 0.40.4; 72 tests OK; preflight digest `357c53fb...`.
- bootstrap, allow-alice, grant-open OK; LISTENING on 39274 with the clone's own state folder.
- `calc 2+2*3` = 8 with no model call; "capital of France" answered Paris by local Qwen (12.6 s).
- stats: open_local_calls 1, model_dispatches 0, 2 requests with status 200. AnythingLLM not connected in this test.
