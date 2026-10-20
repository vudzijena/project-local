# Candidate A reviewed results

Review date: 20 October 2026. A is CLOSED. Sources: the locally retained pre-B checkpoint audit and candidate checkpoint reports to MASTER. This is a sanitized narrative review of human-run observations, not an independent rerun. Raw screenshots, application logs, private sessions and runtime databases are intentionally not distributed.

These are findings from architecture/technology evaluation and configuration, not completion of a Project Local layer. Final system implementation has not started. No evidence status or measurement below is upgraded by the current factual review.

| Test | Status | Observation and remaining boundary |
|---|---|---|
| T1 Non-AI Task | NOT DEMONSTRATED | Menus and an unsaved flow builder were inspected; no deterministic zero-model CSV route or checked editable output was executed. No adaptation built. |
| T2 Allowed Reuse | PARTIAL | Authorized source retrieval returned correct facts and exact preview. Approval of an answer occurred in the comparison chat, not native enforced approval/version/validity/reuse before computation. Zero-model approved-result reuse remains UNKNOWN. |
| T3 Denied/Revoked Source | PARTIAL | Identity-checked Bob was denied saved admin chat (404), document metadata listing and exact-path metadata lookup (401). Alice member was denied the admin private thread (404). Anonymous calls to those three routes returned 401. Existing Alice session workspace lookup changed populated → null after revocation → populated after restoration; identity still showed Alice/default. Membership restored. |
| T4 Local-AI Task | PARTIAL | Five expected facts correct, unknown owner preserved, source control opened exact fixture. Editable deliverable, repeatability and complete external-transfer observation remain UNKNOWN. |
| T5 External-AI Admission | NOT DEMONSTRATED | Local Ollama path configured; no external AI/paid provider invoked in reported trials. No safe fake-provider trial or enforced permission/pricing/reservation/concurrency/retry behavior demonstrated. |
| T6 Interruption/Recovery | PARTIAL | User-run container restart was followed by healthy status; saved chat, document association and preview persisted. Interrupted-task checkpoints, cancellation/worker termination, duplicate effects, stale owners, isolated restore and second-person reproduction remain UNKNOWN. |

T3 limits: no direct content-download, revoked content/search, deletion/cache invalidation or user-session vector-search proof. A developer vector-search request rejected a user credential because an API key was required; that was authentication-type rejection, not proof of workspace filtering. No unauthorized fixture disclosure was observed on the tested routes; this is not a claim about every route.

## Recorded measurements

| Observation | Recorded value | Interpretation |
|---|---|---|
| Saved Query response | 665.433071 s; 278 prompt / 2356 completion tokens; 3.54055 output tokens/s | Correct short final answer with extensive repetitive reasoning; serious delay in this stack |
| Direct short diagnostic 1 | 12.63 s total / 6.43 s load / about 5.65 generation tokens/s | `think=false`; reasoning still appeared; 32-token cap reached |
| Direct short diagnostic 2 | 16.57 s total / 10.70 s load / about 6.14 generation tokens/s | `/no_think`; reasoning still appeared; 32-token cap reached |
| Available Windows RAM | 6.14 GiB unloaded / 3.00 GiB loaded, Chrome closed | Snapshots, not peak task memory |
| Idle A container | 279.9 MiB / 0% CPU | One idle snapshot, not full-stack or peak inference cost |

Different diagnostic prompts/settings are not matched app-overhead measurements. UI 'loading' stages were not independent timings of model disk loading. Full delay attribution, total calls, peak resources, human correction/maintenance cost and accumulated person-hours remain UNKNOWN. Do not infer hardware inadequacy, architecture-wide failure or achieved savings.

## Configuration and conclusions

The [reproduction notes](../../config/candidate-a/README.md) identify the pinned image/model and final settings. Local providers, loopback bindings and disabled tools are configuration observations, not egress verification; the Docker network was not internally isolated and no full traffic capture established containment. No raw runtime exports are included here; the reported measurements above remain summarized evidence.

No complete end-to-end trace established identity/policy → safe approved reuse → admission → checked completion → durable outcome. A remains closed without further optimization. Its gaps inform the comparison; they do not prove an integration could never satisfy the requirements. B setup has started but evaluation is incomplete and work is PAUSED for repository preparation/review; no scored B result is claimed. C remains NOT STARTED / ON HOLD. No final architecture is selected.
