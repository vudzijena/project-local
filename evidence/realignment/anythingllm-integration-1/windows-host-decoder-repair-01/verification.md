# Independent decoder-only review — 12 November 2026

No blocker found to the bounded offline decoder correction. This is not readiness
or approval for a new live snapshot or harness integration.

Independently inspected the pure decoder and six fixture tests, retained passing
log and correction/reconstruction qualifications. Both new-file hashes match the
identities record; both I8 pins match. No tests, queries, subprocess workload,
runtime, Docker, network, model or Git operation was performed. Only this record
was written. Full baseline and old-failure preservation remain author-reported
in this strict one-minute re-review; not independently rehashed here.

The function enforces bytes input and combined 16 KiB bound before processing,
retains exact raw streams/exit and per-stream hashes, uses utf-8-sig, and catches
LookupError/UnicodeError separately. Stdout decode/JSON failure leaves selected
None without erasing raw evidence. A stderr-only decode failure can coexist with
valid parsed stdout; callers must inspect both stream failure fields and exit,
not mistake selected for an overall successful host-status check. Field whitelist,
capture bounds at acquisition and publication/privacy remain caller obligations.
Over-limit input is rejected rather than silently truncated or published.

Retained log records six author-run synthetic fixture tests passing, including
intentional reproduction of the old codec error; no new runtime fact is proved.
The old excerpt is explicitly reconstructed, not an exact historical query file.
Do not rewrite the prior failed capture or treat this function as live wiring.

Actual review/report charge: 1 active minute. Carry 121/480 -> 122/480 known plus
unresolved effort; 4/5 correction-override minutes used, one reserved for MASTER.
The 120-minute threshold is crossed under the explicit correction-only override;
no compliance certification, cap reset, or further runtime authority follows.
