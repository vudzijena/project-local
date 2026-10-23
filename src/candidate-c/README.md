# Closed Candidate C experimental source

Four byte-identical reviewed copies of the executed prototypes/harness. This is
experimental comparison source, not a selected architecture or final implementation.
See [closure](../../evidence/candidate-c/experiment-2026-10-23.md),
[contract](../../docs/comparison/candidate-c-experiment-contract.md) and
[sharing inventory](../../evidence/candidate-c/sharing-manifest.json).

Python standard library only; recorded runtime Python 3.13.2 / SQLite 3.45.3.
All source paths derive from the repository root, with disposable outputs under
ignored `candidate-c/experiment-2026-10-23/`. T3's historical harness imports
`experiments/candidate-c/t2_reuse.py`; a future separately authorized recreation
must place the exact shared t2_reuse.py bytes there. The shared source is unchanged,
so its approval/hash identity is preserved. No execution is authorized by this README.

This is portable inspection material, not a turnkey replay: databases and live
approval state are deliberately absent. A separately approved reproduction would
need fresh isolated fixtures/state, explicit new human approval and unexpired
bindings; historical approval must not be reused or dates bypassed. The reviewed
control metadata specifies the original profile, policy, dependency and approval
bindings. Reconstruction and trial dispatch require a new bounded assignment.
No setup script or new prototype feature was added during Delivery.

The two Markdown outputs resolve their relative source links within the shared
artifact/fixture folders. The T2 artifact still says approval pending inside its
historically approved bytes; the separate approval record is authoritative.
Narrow `.gitattributes` exceptions preserve original fixture/artifact bytes,
including CRLF, so recorded SHA-256 identities survive Git storage/checkouts.
T5/T6 have no execution coverage; second-person reproduction remains unestablished.
