# Requirements and source authority

## Current status supersession — 29 October 2026

The earlier implementation-not-started description below is historical.
Implementation has started under an approved provisional Python/SQLite design;
Increment 1 is human-ACCEPTED within its bounded scope. A/B/C remain CLOSED.
No requirement, acceptance criterion, source-authority rule or unresolved finalist
gate below is changed or waived. This does not accept the full system or qualify
final architecture; further work/live calls need approval. See
[current progress](../progress/README.md) and
[increment evidence](../evidence/build/increment-1/acceptance-2026-10-29.md).

This is a concise sharing summary, not a replacement for the original Design. The latest Blue Audit decisions override conflicting preserved passages. Product names and walkthroughs are not acceptance evidence.

The requirements describe intended Project Local responsibilities, not implemented layers. A/B/C are architecture/technology evaluations against these requirements. The final system implementation has not started; no candidate observation establishes delivery of a Project Local layer. See the [responsibility summary](project-overview.md).

| Requirement | Required outcome | Comparison coverage |
|---|---|---|
| R1 Simple user experience | One starting point; useful status, clarification and review without manual model selection | Across trials; usability is not fully evaluated |
| R2 Reuse before new work | Check authorized existing work and approved workflows before repeating computation | T2 |
| R3 Appropriate processing | Ordinary software/search/local AI/permitted external AI as needed | T1, T4, T5 |
| R4 Privacy boundary | Confidential originals and derivatives stay within authorized scope; all outgoing helpers/search controlled | T3, T5; full boundary remains unqualified |
| R5 Measurement | Equivalent accepted outputs; time, calls, resources, correction effort and cost | All tests; missing data remains UNKNOWN |
| R6 Failure and fallback | Bounded alternatives retain policy; honest blocked/partial outcomes | T5, T6 |
| R7 Reuse technology | Prefer qualified existing components; document actual gaps before custom work | A/B/C comparison |
| R8 Durable completion | Save intent, scope, validated steps and outputs; resume without repeating effects | T6 |
| R9 Controlled execution | Verified identity, scoped files/tools, deadlines, cancellation and bounded attempts | T3, T5, T6 |
| R10 Safe reuse | Permissions before retrieval; approval, source/version/freshness/policy checks and invalidation | T2, T3 |
| R11 Paid-capacity admission | Reserve bounded liability before every eligible external attempt; no bypass by helpers/retries | T5 |

## Non-negotiable finalist gates

Ordinary processing without AI; excluded denied/revoked sources and safe reuse/invalidation; zero prohibited transfers including helpers/search/caches; checked useful artifacts; actual worker cancellation; restart without duplicate effects; stale-worker exclusion; zero-budget paid denial; isolated restore; and reproduction by another team member. Partial comparison evidence does not waive a gate.

Privacy/identity/policy denials cannot be overridden by model confidence, a local outage or a fallback. The model cannot grant itself authority. Unknown classification or pricing blocks external dispatch. OpenAI through one controlled broker is the proposed paid-AI exception; preserved Bedrock examples are superseded. No paid call is authorized by these notes.

Human-reviewed generic subtasks may eventually be separated from confidential context, with recombination local. Automatic anonymization is not required for the MVP. Biography facts require source grounding and human review; cognitive-decline research is not an automated clinical assessment.

Measure cost per accepted task, including failed work, hardware, energy, maintenance and corrections. Calls, tokens, subscription capacity and money are different quantities. No savings or numeric break-even is established.

## Original sources retained locally, not included

- `Project Local Discovery Stage - Updated Findings (2).docx`: Discovery Handoff to Design, fixed rules and research/workflow memory.
- `Updated Project Local Design Section 1 - Blue Audit Updates (1).docx`: 1.A R8–R11; 1.B/1C scope; 2.A fair A/B/C comparison; 2.B conditional selection.
- `Updated Project Local Design Section 2 - Blue Audit Updates (1).docx`: 3.A flow; 3.B/3C output quality; 4.A/4E identity and derivatives; 4.B/4F external admission; 4.C records; 4.D recovery.
- `Updated Project Local Design Section 3 - Blue Audit Updates (1).docx`: 5.A/5.B economics/admission; 6.A–6.D stack/contracts/trials; 7.B finalist gates.

These document passages were reviewed. Underlying external audits and research cited within them were not independently rerun or fully revalidated for this repository preparation. Original documents require a separate publication review before inclusion.
