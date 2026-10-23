# Comparison results matrix

Current closeout — 23 October 2026: A/B/C are CLOSED at approved boundaries.
The table supersedes the original 20 October snapshot for B T1/T2/T6 and C.
C T1–T4 acceptances are reviews of recorded executions, not independent reruns or
second-person reproduction. A entries and B T3–T5 are unchanged. No architecture
selection or final implementation follows; unmatched timings are not rankings.

| Test | A: AnythingLLM | B: Goose | C: Narrow coordinator |
|---|---|---|---|
| T1 Non-AI Task | NOT DEMONSTRATED | NOT DEMONSTRATED — bounded v1.55.0 source check; no supported complete zero-model CSV path established; no execution or CSV artifact | DEMONSTRATED — bounded deterministic CSV route |
| T2 Allowed Reuse | PARTIAL — retrieval only; enforced approved reuse unverified | NOT DEMONSTRATED — documentation/source-only finding under frozen B setup; required eligibility controls and execution evidence not established; runtime UNKNOWN | DEMONSTRATED — approved exact-result reuse route |
| T3 Denied/Revoked Source | PARTIAL — selected access and live lookup revocation checks | UNKNOWN — no result recorded | DEMONSTRATED — bounded positive/denied/revoked route |
| T4 Local-AI Task | PARTIAL — correct source-grounded facts; no checked editable artifact/repeatability | UNKNOWN — no result recorded | DEMONSTRATED — one checked local-AI Markdown artifact |
| T5 External-AI Admission | NOT DEMONSTRATED | UNKNOWN — no result recorded | NOT DEMONSTRATED — untested admission gap; runtime subcontrols UNKNOWN |
| T6 Interruption/Recovery | PARTIAL — idle data persistence only | NOT DEMONSTRATED — bounded v1.55.0 documentation/source-only finding; runtime UNKNOWN | UNKNOWN — untested cancellation/recovery |

Correction — 22 October 2026: the human project owner approved reconciliation of
B T1 against its existing source-check report. Only B T1 supersedes the original
20 October snapshot; T2–T6 are unchanged. This is a bounded Goose v1.55.0
source-check finding, not a failed execution or proof of impossibility. No
candidate/tool execution occurred and no CSV artifact was produced. Runtime
behavior, output correctness and actual call counts remain UNKNOWN. See the
[B T1 provenance and limitations](candidate-b.md#t1-evidence-reconciliation--22-october-2026).

T2 correction — 22 October 2026: following owner-reported MASTER acceptance, the
human project owner approved B T2 as NOT DEMONSTRATED, a documentation/source-only
finding under the frozen Candidate B setup. Required eligibility controls and
execution evidence were not established; runtime behavior remains UNKNOWN. No
Candidate B runtime activity occurred. This is not a failed execution or proof
that Goose cannot support T2. B remains PAUSED; T3–T6 are unchanged. This correction
supersedes the earlier T2 UNKNOWN entry and the T1 correction's historically scoped
statement that T2–T6 were unchanged. See the
[B T2 provenance, control gaps and limitations](candidate-b.md#t2-evidence-reconciliation--22-october-2026).

A's saved Query response metric was 665.433071 seconds for a tiny meeting task. This is serious delay in that tested stack; application overhead, hardware contribution and all stage timings were not isolated. B has no comparable measurement here. No achieved savings, energy advantage, complete privacy compliance or final qualifier pass is established.

See [A findings](candidate-a.md), [B status](candidate-b.md), [C status](candidate-c.md), [definitions and limits](protocol.md), and [reviewed evidence](../../evidence/candidate-a/reviewed-results.md). Missing evidence must not be converted into an architecture-wide impossibility claim.

Closeout correction — 23 October 2026: owner accepts Verification's transition
reconciliation and closes B; C's bounded T1–T4 outcomes and closure are accepted.
Earlier PAUSED/unchanged-test wording above is historical. See [B T6](candidate-b.md#t6-reconciliation-and-closure--23-october-2026)
and [C reviewed evidence](../../evidence/candidate-c/experiment-2026-10-23.md).
C's missing external route does not demonstrate admission; SQLite does not
demonstrate recovery. All unresolved finalist gates remain.
