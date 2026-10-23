# Comparison results matrix

Snapshot: 20 October 2026. A evaluation CLOSED, evidence and limitations preserved. B setup started; evaluation incomplete; work PAUSED for repository preparation/review. C NOT STARTED / ON HOLD. No scored B/C result is claimed. A entries summarize reported evidence, not independent reruns. A/B/C are architecture/technology evaluations, not system layers; final architecture is unselected and final Project Local implementation has not started.

| Test | A: AnythingLLM | B: Goose | C: Narrow coordinator |
|---|---|---|---|
| T1 Non-AI Task | NOT DEMONSTRATED | NOT DEMONSTRATED — bounded v1.55.0 source check; no supported complete zero-model CSV path established; no execution or CSV artifact | UNKNOWN — on hold |
| T2 Allowed Reuse | PARTIAL — retrieval only; enforced approved reuse unverified | UNKNOWN — no result recorded | UNKNOWN — on hold |
| T3 Denied/Revoked Source | PARTIAL — selected access and live lookup revocation checks | UNKNOWN — no result recorded | UNKNOWN — on hold |
| T4 Local-AI Task | PARTIAL — correct source-grounded facts; no checked editable artifact/repeatability | UNKNOWN — no result recorded | UNKNOWN — on hold |
| T5 External-AI Admission | NOT DEMONSTRATED | UNKNOWN — no result recorded | UNKNOWN — on hold |
| T6 Interruption/Recovery | PARTIAL — idle data persistence only | UNKNOWN — no result recorded | UNKNOWN — on hold |

Correction — 22 October 2026: the human project owner approved reconciliation of
B T1 against its existing source-check report. Only B T1 supersedes the original
20 October snapshot; T2–T6 are unchanged. This is a bounded Goose v1.55.0
source-check finding, not a failed execution or proof of impossibility. No
candidate/tool execution occurred and no CSV artifact was produced. Runtime
behavior, output correctness and actual call counts remain UNKNOWN. See the
[B T1 provenance and limitations](candidate-b.md#t1-evidence-reconciliation--22-october-2026).

A's saved Query response metric was 665.433071 seconds for a tiny meeting task. This is serious delay in that tested stack; application overhead, hardware contribution and all stage timings were not isolated. B has no comparable measurement here. No achieved savings, energy advantage, complete privacy compliance or final qualifier pass is established.

See [A findings](candidate-a.md), [B status](candidate-b.md), [C status](candidate-c.md), [definitions and limits](protocol.md), and [reviewed evidence](../../evidence/candidate-a/reviewed-results.md). Missing evidence must not be converted into an architecture-wide impossibility claim.
