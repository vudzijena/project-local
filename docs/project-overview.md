# Project overview

## Current status supersession — 29 October 2026

The earlier not-started wording in this document is historical. A/B/C remain
CLOSED. A provisional local Python/SQLite starting design is approved and
implementation has started. The human owner ACCEPTED Increment 1 within its
summarize -> human review/approve -> exact-result reuse scope on 29 October.
This does not accept the complete system or qualify the final architecture.
Intended responsibilities and semester requirements below are unchanged; further
work/live calls need approval. See [current progress](../progress/README.md) and
[reviewed acceptance evidence](../evidence/build/increment-1/acceptance-2026-10-29.md).

Project Local investigates a task-processing system for Wishplay first, with wider organizational use as a future direction. Users should request useful work without selecting models or infrastructure. The system should avoid repeating current approved research, reuse validated workflows, and use ordinary tools when AI is unnecessary.

The final Project Local system implementation has not started. Discovery, design, configuration, architecture/technology evaluations and experimental evidence are the work completed so far. A/B/C name alternative implementation approaches being evaluated; they are not sequential system layers.

## Intended responsibilities, not selected components

These concerns describe what the intended system must address. They do not assign products, services, languages or numbered implementation layers:

- Policy, verified identity, permissions and permitted data boundaries.
- Safe reuse of approved results and workflows, including validity and source changes.
- Orchestration: deciding and coordinating which processing is necessary.
- Ordinary software processing for tasks that do not need AI.
- Local AI when appropriate, subject to measured quality and resources.
- Controlled external AI only for eligible, authorized work with admission limits.
- Output validation, task state, cancellation, recovery and duplicate-effect prevention.
- User interaction, understandable status, clarification and human review.

The intended order is: verified identity and scope → local classification/policy → permitted retrieval → approval/version/freshness checks → necessary computation → admission of each operation → execution and artifact checks → delivery and recorded outcome. Access precedes retrieval because retrieval itself can disclose restricted information.

Research/result reuse returns an authorized valid artifact. Workflow reuse applies approved instructions to a new input. Retrieval-augmented generation (RAG) finds source context for a newly generated answer; it is not by itself approval-controlled reuse.

## Semester boundary

One local computer, one trusted operator and synthetic/public data form the bounded pilot. Representative tasks include meeting summaries, biography drafts and public research. The wider Design also calls for checked document/data/software outputs. The six-test comparison is a feasibility stage; it does not claim completion of that wider program.

Confidential Wishplay patient information must remain local. Current tests use fictional content, not real patient records. Confidentiality extends to private code, documents, derived indexes, caches and outputs. Public-service search wording can also leak private context. Local configuration is not proof of containment.

The laptop trial uses 16 GB RAM and CPU inference. Larger local work may queue; neither speed nor cost superiority is assumed. The Design's longer-term 2 TB primary storage expandable to 8 TB plus separate backup remains a requirement not met by the small laptop trial's available space alone.

## Current stage

A, B and C are CLOSED at their approved experimental boundaries. B has source-only
NOT DEMONSTRATED findings for T1/T2/T6 and untested T3–T5. C has bounded accepted
T1–T4 evidence; T5 admission is NOT DEMONSTRATED and T6 untested/UNKNOWN. See the
[results matrix](comparison/results-matrix.md). No final architecture is selected
or implementation started. No production deployment, distributed devices,
automatic anonymization or autonomous changes to real projects are authorized.
