# Windows host decoder repair01 — offline freeze

12 November2026. Owner-approved decoder/retention correction ONLY under fresh5
shared-active-minute override; author cap3, Verification1 and MASTER1 reserved.
No process/service query, subprocess, Docker, network/model/frontend/Git action or
fresh snapshot. Application/query/capture logic not redesigned or executed.

Minimal prior decoder boundary reconstructed from the failed inline transcript:
stdout.decode('utf8-sig') inside a ValueError/UnicodeError handler. LookupError
escaped and lost transient stdout/stderr/exit before return. This excerpt is
labelled reconstructed, not an original file or exact whole-query baseline.

New windows_host_decoder_01.py is a PURE function accepting supplied captured bytes
and exit code. It checks the combined16KiB bound, retains exact stdout_raw,
stderr_raw, exit_code and lengths/hashes BEFORE decode; uses correct utf-8-sig;
catches LookupError AND UnicodeError separately for each stream; explicit
failure markers retain raw bytes and exit even if either decoder fails. JSON
parse failure also preserves raw/exit. No replacement text or fabricated field/
status value; selected=None on failure. Returned raw bytes are bounded LOCAL
private evidence, not automatic publication. Existing allowed-field selection
remains the caller's unchanged responsibility. No query capability or launcher
added; this function has not been wired into a new runtime snapshot.

Exact new-file diff:new-files.diff. Conceptual old-excerpt/new-function comparison:
decoder-behavior.diff; do not mistake reconstruction for historical file edits.

Actual local fixtures:6PASS in0.021s; BOM/non-BOM stdout AND stderr; exit0/1/2/unknown;
old bad-codec LookupError reproduced, corrected decode passes; forced invalid codec
and invalid UTF8 retain both streams/exit; malformed JSON retains raw/exit; exact
combined16KiB accepted, over-limit rejected without silent truncation. Runtime
Popen/run/socket/connect guards assert no real invocation. No tests failed; old
codec failure is intentionally reproduced in fixture. No live host-status fact or
independent/owner validation inferred. Raw bytes in fixtures are synthetic only.

- .local/project-local/skarva-development/anythingllm-integration-1/windows_host_decoder_01.py: 07d2a805bee2388a87e36adc1b981b83c021bb731d7eef182c39f4fc11587256
- .local/project-local/skarva-development/anythingllm-integration-1/test_windows_host_decoder_01.py: 1bbc6f177f04444d7cadf25b1ae19f38b30aedef3c23bd33765a5e3fc80fb424

Old windows-host-status-01 result and findings hashes unchanged. All927 baseline
files rehashed; changes:["progress/README.md"] under MASTER-owned progress only.
All736 prior-runtime hashes and both I8 pins unchanged. Historical failure/evidence,
CSV/I13 state/approvals/fences preserved; no shared progress/Verification/source edit.
Full new file/diff/test identities in identities.json. No original codec failure
record rewritten; no proposed new snapshot executed or approved by this correction.

Start12:11:43 Toronto, recording2026-11-12T12:12:52.534710-05:00; charge3 active minutes
including1-minute closing allowance, within3m. Carry118 ->121/480 known PLUS
unresolved preparation; BEFORE Verification1m and MASTER1m reserves. Author uses
3/5 override minutes; no accounting reset/cap increase or checkpoint-
compliance claim. The cumulative120-minute checkpoint is reached/threatened when
unknowns are included; this explicit override covers ONLY this correction/review.
STOP now for Verification; any new snapshot needs separate owner release. Do not
infer or assign owner effort or spend protected writing/rehearsal time.
