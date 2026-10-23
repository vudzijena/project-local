# Evidence handling

This folder contains reviewed narrative evidence and selected fictional artifact/control extracts, not raw application logs, database exports, browser storage, credentials, network archives or runtime state. No runtime storage content was copied here.

Candidate A's reports were checked against the supplied checkpoint and MASTER history. Underlying browser screenshots and user-run outputs were not independently rerun for repository preparation and are not bundled. A reviewer can assess the claims/limits but cannot replay every HTTP result from this sharing set alone.

- [Reviewed A results](candidate-a/reviewed-results.md): observations, measurements, gaps and provenance.
- [Historical A checkpoint audit](candidate-a/checkpoint-audit.md): reviewed copy of the pre-B audit, with an explicit historical-status wrapper and sanitization note.

Use DEMONSTRATED only for a bounded supported observation, PARTIAL for incomplete test coverage, NOT DEMONSTRATED for absent required execution evidence, and UNKNOWN for untested/unavailable sub-results. These reports are not a security certification or final architecture acceptance.

Before adding evidence, review content for secrets, cookies, authorization headers, personal tabs, internal absolute paths, private data and unsupported status claims. Record fixture/configuration, observer, source and limitations. Retain raw evidence privately outside this sharing set; do not export an entire runtime directory. Review actual file contents before any future staging; ignore rules alone cannot detect embedded secrets.

- [C closeout](candidate-c/experiment-2026-10-23.md): bounded accepted T1–T4, reviewed fictional artifacts/extracts; no independent reproduction or T5/T6 pass. Databases, raw traces and logs remain excluded.
