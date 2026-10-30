# Architecture alternatives

## Current status supersession — 29 October 2026

Earlier not-started/unselected wording below describes the historical candidate
comparison. A/B/C remain CLOSED; a provisional Python/SQLite starting design is
approved. Implementation has started and Increment 1 is human-ACCEPTED within
its approved scope. The full system and final architecture are not qualified.
Candidate evidence, alternative meanings and comparison requirements are unchanged;
no challenger or new work is activated. See [decision record](decisions.md) and
[reviewed increment evidence](../../evidence/build/increment-1/acceptance-2026-10-29.md).

The decision strategy is reuse and policy first. That does not select a custom controller or a particular product.

A/B/C are alternative architecture/technology evaluations, not Project Local Layer 1, Layer 2 and Layer 3. The final system implementation has not started. Intended responsibilities are separate from these candidates and do not yet determine a component layout.

| Option | Approach | Candidate and present status | Main question |
|---|---|---|---|
| A | Document workspace | AnythingLLM Docker 1.18.0; CLOSED | Can document capabilities meet the processing and control requirements with limited adaptation? |
| B | Execution assistant | Goose v1.55.0; CLOSED at bounded source-only evidence state | Can task/tool execution supply useful outputs and mandatory controls without excessive integration? |
| C | Narrow coordinator | Disposable typed Python CLI prototypes; CLOSED; bounded T1–T4 accepted, T5/T6 gaps | Does a small custom layer fill demonstrated A/B gaps at acceptable implementation and maintenance cost? |

Hermes Agent and Agent Zero are B alternatives; OpenJarvis is a conditional B challenger, not C. No challenger is automatically activated. FastAPI/Pydantic are a proposed C baseline; DBOS, LangGraph or other workflow layers need evidence of a specific gap before adoption.

Test complete configured approaches against the same outcomes. Allow small adapters equally, identify them and count their cost. Do not give C credit for hypothetical code, or declare all document workspaces impossible from one untested feature in A. Compare the same local inference configuration where technically compatible and record deviations.

Repository existence, popularity, model memory headlines and vendor benchmarks do not establish local performance, isolation, output quality or license suitability. Exact installed combinations need qualification; open-source application licensing does not automatically cover every dependency/model or publication right.

See the [protocol](../comparison/protocol.md) and [decision record](decisions.md). No final selection has been made.
