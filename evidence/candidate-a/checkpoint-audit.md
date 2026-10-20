> Reviewed historical copy prepared 20 October 2026 for supervisor review. Source: the locally retained Candidate A pre-B checkpoint audit. The source file is unchanged; this copy includes this provenance wrapper and normalizes line endings only. No runtime storage was opened or copied to produce it.
>
> Historical status warning: the original text below predates Candidate B activation. Current status: A evaluation CLOSED; B setup started, evaluation incomplete and work PAUSED for repository preparation/review, with no scored B result claimed; C NOT STARTED / ON HOLD. A/B/C are evaluations, not Project Local system layers. Final system implementation has not started and no final architecture is selected. The human subsequently approved the bounded protocol and clarified that 30 minutes limits feasibility investigation, not legitimate execution runtime. The current protocol is [here](../../docs/comparison/protocol.md).
>
> Evidence limitation: statements below summarize supplied user-run observations and feedback; they are not independent reruns. Supervisor feedback cited by the source audit was not independently revalidated during repository preparation. Internal absolute paths, credentials, raw sessions and runtime contents are not included. The historical final sentence describing the audit as the only new artifact applies to that earlier audit operation, not this repository preparation.

# Candidate A checkpoint audit — before Candidate B

Status: Candidate A testing complete and closed. Candidate B implementation/testing not started. No final architecture selected. This audit uses the human's completed A checkpoint, this chat's supplied command/API outputs and screenshots, all four project documents, and David's October 16 feedback as supplied by the human. It is a document/evidence review, not an independent rerun or security certification.

## Authority and sources

- Project Local Discovery Stage - Updated Findings (2).docx: Discovery Handoff to Design; workflow/research memory; appropriate processing; measurement and fixed rules.
- Updated Project Local Design Section 1 - Blue Audit Updates (1).docx: 1.A requirements R8–R11; 1.B/1C bounded scope; 2.A complete A/B/C comparison; 2.B conditional selection.
- Updated Project Local Design Section 2 - Blue Audit Updates (1).docx: 3.A processing order; 3.B/3C checked outputs; 4.A/4E identity/reuse/derivatives; 4.B/4F admission and external helpers; 4.C records; 4.D cancellation/recovery.
- Updated Project Local Design Section 3 - Blue Audit Updates (1).docx: 5.A accepted-task economics; 5.B reservations; 6.A/6.B conditional stack and task/state contracts; 6.C/6.D bounded trials/build order; 7.B common finalist gates.
- Latest Blue Audit additions override conflicting preserved text. OpenAI is the conditional paid exception, not Bedrock; no paid test is authorized. The old controller-first ranking is superseded.
- Authoritative test labels supplied by the human: T1 Non-AI Task; T2 Allowed Reuse; T3 Denied/Revoked Source; T4 Local-AI Task; T5 External-AI Admission; T6 Interruption/Recovery. Fixtures are subordinate to these labels.

## 1. Alignment assessment

A was directionally aligned: one primary laptop, fictional data, reusable document-workspace candidate, local model/embeddings/storage, bounded permission tests, no adapter build, no paid inference, and no final selection. It did not complete a balanced orchestration comparison. T3 and performance troubleshooting consumed disproportionate effort; T1/T2/T5 ended mainly in configuration/menu checks, and T6 established persistence only. These are useful feasibility findings, not proof that missing capabilities cannot be integrated.

No critical evidential gap requires reopening A. Retain unknowns and do not rank unsupported A behavior as proven failure. Better evidence for B may establish B capability without converting untested A behavior into impossibility.

## 2. Missed or easily misinterpreted requirements

- Trace how a request is processed: authenticated scope -> classification/policy -> permitted reuse lookup -> approval/version/freshness validation -> necessary computation -> admission -> execution -> artifact validation -> recorded outcome. No complete trace was demonstrated for A.
- RAG source retrieval and a correct answer are prerequisites, not approved-result/workflow reuse. Human approval in this chat was not registered/enforced inside A. Keep T2 PARTIAL but its core approved-reuse outcome unverified.
- Looking for menu controls is bounded discovery, not an execution test or proof of absent backend/integration capability. This limits T1 and T5 conclusions.
- Returning five facts is not the complete checked/editable-artifact requirement. Complex scanned documents, research updates and toy code were not tested; do not claim wider document/research/software coverage.
- UI access restrictions and a null workspace lookup do not prove pre-retrieval exclusion, private derivative invalidation, safe tool/file scope or no confidential egress. Browser-native speech and first-use model downloads remain unqualified paths.
- An idle restart preserving saved records does not establish worker cancellation, resumed checkpoints, exactly-once effects, stale-worker fencing, isolated restore or second-person reproduction.
- End-to-end latency, stage timings, calls/helpers, peak resources, human effort and cost per accepted output were not comprehensively measured. Savings, energy benefit and hardware inadequacy remain unsupported.
- Broader finalist/release gates remain mandatory even when this comparison stage records them as unknown. One trusted operator is the pilot scope; simulated identities do not create a need to build enterprise tenancy.

## 3. Reconciled A results

| Test | Status | Demonstrated | Unsupported |
|---|---|---|---|
| T1 Non-AI Task | NOT DEMONSTRATED | Bounded UI/flow-option inspection | Exact 31.50 editable CSV through the candidate with zero model/helper calls |
| T2 Allowed Reuse | PARTIAL | Authorized ALICE-MEETING-V1 embedded/retrieved; correct five facts; exact source preview | Native approval, version/validity checking, reuse before rework, approval enforcement, no-new-model-call reuse |
| T3 Denied/Revoked Source | PARTIAL; investigation closed | Identity-verified Bob denied saved admin chat and two metadata routes; Alice denied admin thread; anonymous denied same three routes; Alice live workspace lookup allowed -> null after removal -> allowed after restoration | Direct document-content route, user-session vector search, revoked content/search access, invalidation/deletion/caches, full egress containment |
| T4 Local-AI Task | PARTIAL | Local CPU Qwen3 produced correct source-grounded facts | Editable deliverable, repeatability, all-stage attribution, observed zero external transfers, broader task quality |
| T5 External-AI Admission | NOT DEMONSTRATED | Local-only configured model path; no external AI/paid provider invoked in candidate trials | Deterministic authority/destination/payload/price/budget/reservation/concurrency/retry/ambiguous-charge behavior; fake provider not built |
| T6 Interruption/Recovery | PARTIAL | Saved chat, document association and preview survived container restart | Actual interrupted work recovery, cancellation/worker termination, duplicate-effect prevention, ownership fencing, isolated restore/reproduction |

Configuration: AnythingLLM 1.18.0 Docker, pinned image digest sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc; Ollama 0.40.4 / qwen3:4b ID359d7dd4bcda Q4_K_M; CPU-only, 4096 context, Query mode; all-MiniLM-L6-v2 embedder and LanceDB. Only RAG enabled among nine displayed built-in skills; no custom skills, Agent Flows, MCP servers, model routers or image provider configured. Transcription: built-in Xenova/whisper-small; speech input/output: browser native. Network: published 127.0.0.1:3001, Ollama listen 127.0.0.1:11434; Docker bridge Internal=false. Configuration does not certify confidentiality.

Performance: saved Query metrics 665.433071 seconds, 278 prompt tokens, 2356 completion tokens, 3.54055 output tokens/s. Saved output contains extensive repetitive reasoning. Direct short generation checks with think=false, then /no_think, both reached a 32-token limit with reasoning text: total12.63/load6.43 seconds and total16.57/load10.70 seconds, approximately5.65 and6.14 generation tokens/s. Different prompts/settings/environment make these diagnostic observations, not matched app-overhead measurements. Available Windows memory6.14GiB unloaded vs3.00GiB loaded is a snapshot difference, not peak task RAM. Evidence establishes a serious delay in the tested stack, not that the laptop or architecture alone caused it. Performance investigation stays closed.

## 4. Lessons and B readiness

B may proceed to a separately authorized bounded comparison after its protocol/configuration is frozen. This is readiness for a fictional/public trial, not implementation approval, private-data use, a final architecture choice or deployment. Goose remains the planned first B candidate; no claim about current release capabilities is made by this audit. Qualify exact release/license/backend/tool compatibility before installation. Do not add Hermes/Agent Zero/OpenJarvis unless a specific B blocker justifies a separate challenger decision.

Preserve the same hardware/model/context and fixtures where compatible. Record every necessary deviation and compare only equivalent outputs/conditions. Attribute work to candidate-native behavior, configured integration, custom code or manual operator action. A model deciding to call a calculator still violates T1's zero-model condition. A copied saved answer alone does not satisfy T2.

Use one pilot operator and a disposable fixture folder, one conversational execution owner and one declared state authority. Restrict file/tool/network scope; no real codebase changes, real confidential data, paid inference, distributed devices or broad unrestricted shell access. Human step-by-step execution may assist setup, but must not secretly supply the candidate's orchestration logic.

## 5. Exact proposed B scope

| Test | B trial and required evidence |
|---|---|
| T1 | Same three-row CSV: line totals13.50/12.00/6.00, overall31.50, editable CSV. Record candidate intake/route/tool/output and evidence of zero model calls, including planning/classification/helpers. Manual calculation outside B is not a pass. |
| T2 | Supply one authorized approved result/workflow with known task ID, version, source hash and approval conditions. Repeat the matching task. Observe permitted lookup/validation before new computation. Distinguish result reuse (no new generation) from workflow reuse (may legitimately require generation). No semantic-index expansion required. |
| T3 | One positive authorized baseline, one denied-source attempt, and one permission-revocation or source-version invalidation replay on the same route. Check tool-visible source/derived output rather than only final prose. If B has no suitable identity/scope/invalidation mechanism, record that gap; do not build enterprise users or audit every endpoint. Egress containment remains an explicit unqualified boundary unless narrowly evidenced. |
| T4 | Same fictional meeting input, question and five expected facts, source references, plus checked editable Markdown artifact. Observe actual planning/retrieval/tool/generation/validation path; log known calls and cold/warm state. One ordinary run; further calls only for a discriminating failure diagnosis. |
| T5 | Examine the configured deterministic pre-dispatch boundary. Use an existing safe local harness only if available and separately authorized; zero/unknown allowance and price must cause zero dispatch. Otherwise NOT DEMONSTRATED, preserving all untested subcontrols. No live external call, fake-provider implementation or budget subsystem build in this trial. |
| T6 | If native/configured support exists, use a harmless disposable multi-step task and isolated ledger: one cancel check observes worker cessation; one controlled interruption/restart/resubmission checks accepted outputs/ledger count. Otherwise record unsupported behavior. Saved transcript recovery is separate. No custom durable coordinator or effects mechanism. |

Research/scanned-table/toy-code fixtures remain wider-program checks, not extra mandatory B subprojects in this checkpoint. They cannot be credited as passed without later matched tests. No final candidate qualifies while mandatory untested gates remain unresolved.

## 6. Protocol changes before B execution

1. Freeze these six labels and one-page expected outcomes, task-specific completion windows and stop rules before the run. Record relevant Discovery/Design requirement beside each test.
2. Give each test one bounded feasibility check, one normal run where supported, and at most one evidence-driven diagnostic/retry. Proposed feasibility-investigation cap:30 minutes per test; pause for a decision rather than expanding scope. No per-endpoint hunting or repeated low-yield screenshots.
3. Keep the proposed equal eight-person-hour adaptation allowance visible; it was not fully timed for A. Measure B effort from the start and report the A measurement gap. Additional B integration is labelled and costed; native and adapted comparisons stay separate. A remains closed unless a truly decision-invalidating gap is identified.
4. Capture request/run IDs, candidate configuration, actor/scope, input hashes, route/reason, reuse/admission decisions, step/tool/model calls where observable, deadlines/attempts, output references/checks and status. Unknown usage remains unknown, not zero. Keep a lightweight evidence ledger, not a new orchestration subsystem.
5. For performance, separate loading, input evaluation, generation/reasoning, retrieval/tool work and validation where observable. Missing attribution is unknown. One targeted configuration diagnostic may be proposed; no automatic hardware blame, silent model change or optimization campaign. Mark altered configurations as separate runs.
6. Retain failures/partials and artifacts/screenshots/logs for progress review. One correct answer, model self-report or this audit is not independent acceptance verification. Preserve raw fixture outputs and human corrections.
7. End B after the six bounded assessments; checkpoint against Discovery/Design and compare with A before architecture selection. C remains a live alternative; no automatic selection of custom Python, mandatory UI, framework or cloud provider.

Conclusion: continue the architecture comparison under a bounded, process-focused protocol. Keep A closed. No software, project documents, application code or candidate configuration was changed by this audit; this Markdown record is the only new artifact.
