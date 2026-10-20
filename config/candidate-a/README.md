# Candidate A observed configuration and limited reproduction

**A is CLOSED.** These notes describe the tested configuration for review and a later separately authorized reproduction. They do not request reopening A or certify installation, isolation, restore or reproducibility on another machine. No runtime configuration file was copied.

This is an evaluated third-party technology configuration, not a completed Project Local layer. The final Project Local implementation has not started and no final architecture has been selected. The steps below are a limited reproduction guide, not a transcript or new acceptance result.

## Reported versions and host

| Item | Recorded value |
|---|---|
| Application | AnythingLLM Docker 1.18.0, Linux amd64 |
| Image | `mintplexlabs/anythingllm@sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc` |
| Local inference | Windows Ollama 0.40.4; qwen3:4b, ID `359d7dd4bcda`, Q4_K_M |
| Inference settings | CPU-only; context 4096; keep alive 5 minutes; model reported 3.2 GB loaded |
| Final workspace mode | Query; earlier Agent-mode trials are separate observations |
| Embedding / storage | Built-in all-MiniLM-L6-v2; LanceDB |
| Final enabled agent skill | RAG only; other displayed skills off; no custom skills/flows/MCP/model routers |
| Other observed defaults | Built-in Xenova/whisper-small transcription; browser-native speech input/output; no image provider; not privacy-qualified |
| Primary host | HP EliteBook 850 G6; i7-8565U, 4 cores/8 threads; 16 GB DDR4 2400 MT/s; NVMe; UHD 620 not relied on for acceleration |
| OS / WSL | Windows 11 Pro 25H2 build 26200.9457; reported WSL 2.6.1; virtualization enabled |

Docker engine output reported version 29.8.2, Linux x86_64 and 7.664 GiB VM memory. Earlier command outputs had differing CLI versions and reported kernels; do not silently treat these as a single reconciled machine image. Capture actual versions for any future reproduction. No separate Ubuntu distribution was required for the observed Docker setup.

## Storage and network contract

The existing local container is named `project-local-candidate-a`. Its private host storage directory is bound to `/app/server/storage`; its private environment file is bound to `/app/server/.env`; `STORAGE_DIR=/app/server/storage`. Existing host absolute paths are deliberately omitted. A reproducer chooses an isolated private location, not `docs/`, `fixtures/` or `evidence/`, and never shares its contents.

UI binding: `127.0.0.1:3001` on the host to container port 3001. Windows Ollama API: `127.0.0.1:11434`; the application used `http://host.docker.internal:11434` to reach it from Docker. Keep credentials private and use fresh synthetic accounts. The observed Docker bridge had `Internal=false`; no complete egress-isolation proof exists. A loopback UI binding does not block outbound calls.

## Limited synthetic procedure for a later approved reproduction

1. Qualify exact versions/licenses and CPU-only compatibility; use isolated persistent state and declare resource/deadline limits. Do not import existing runtime state.
2. Configure the local model, embedding and vector providers above; record deviations and full model identity available to the reproducer. Qwen model and app licenses require their own pinned-source review.
3. Create fresh private administrator and fictional test-user accounts. Assign only the permitted test user to a disposable workspace. Do not reuse or publish real passwords.
4. Ingest [alice-meeting-v1.txt](../../fixtures/synthetic/alice-meeting-v1.txt) into the workspace document store and complete embedding. A chat attachment is a different path.
5. In a new Query thread without attachment or `@agent`, the recorded question was: '/no_think What workshop budget did Maya approve, who must draft invitations and by when, what remains undecided about the venue and its owner, and when is the next meeting? Cite the workspace source.' Compare with [expected results](../../fixtures/synthetic/expected-results.md) and open the actual source preview. The `/no_think` instruction was included but did not establish that reasoning was disabled.
6. Record duration, all known calls, reasoning mode, cold/warm state, output and validation. Earlier `/no_think` instructions and `think=false` diagnostics did not reliably suppress reasoning in the tested paths; do not assume suppression works.

This describes a source-grounded answer check, not every T1–T6 control. Actual worker cancellation, restart recovery, admission, invalidation, isolated restore and independent reproduction require their own evidence. Do not repeat an idle restart and label it durable task recovery. Use only fictional data until the privacy boundary is separately qualified.
