# Increment 8: local decision handoff — approved 4 November 2026

Direct owner approval in MASTER adopts Design and Research proposal turn
`01a1a792-98db-7ca2-8f6f-3d2c8809fde8`. Implementation baseline is the delivered
`8b7591074070188ee53b236db7c78ab853fb6ccb`, not the working tree with later records.
Purpose: R2/R10, one local CLI lookup for one registered decision ID (I7 acceptance),
and one owner-mediated manual fresh-chat walkthrough. Implementation and Integration
owns detailed work. The repository is authoritative; the handoff is a derived view
and provides context only, never execution authority.

## Reviewed source register and pre-implementation gate

MASTER reviewed the following exact passages. Byte ranges are zero-based and
end-exclusive. SHA-256 values refer to raw bytes. The local I7 sharing manifest
records the reviewed delivered payload identities: the first 30,783 bytes of the
current decision record and all 2,782 bytes of reviewed evidence matched those
identities. This was a local hash comparison, not a fresh Git/remote check.

| Source | Registered passage | SHA-256 / identity |
|---|---|---|
| `docs/architecture/decisions.md` | `Increment 7 accepted within scope — 3 November 2026`, bytes `[29880,30783)` | `5698af54e18869f9dabddcb0e770e2d78966687006b839121f8ff7eb4caa5cff` |
| Same decision record | `Increment 7 delivery closeout`, bytes `[30784,31394)`; post-delivery owner-reported status only | `01182873fd60d6bbf6bbbd8fc9ec249e477d2365bee98b1bafd51d2569418f31` |
| `evidence/increment-7/reviewed-evidence.json` | JSON pointers `/date`, `/scope`, `/approval_boundaries`, `/owner_walkthrough`, `/author/passed`, `/author/approvals`, `/author/initial_failure`, `/verification`, `/limits` | Whole reviewed evidence file: `b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed` |

The current decision file, including the I7 closeout and appended I8 scope decision,
has SHA-256 `024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a`.
The closeout supersedes the acceptance passage's preparation-pending language,
not the accepted scope, evidence or limitations. Do not render that historical
delivery instruction as current work. The parallel progress closeout is supporting
context, not a lookup input. Do not include delivery routing details in the handoff.

Before coding, Implementation and Integration must verify the delivered baseline
and registered identities, resolve the known post-delivery append, and confirm the
fixed ID, permission boundary and exact locator mapping. Stop if authority is
unclear. At lookup, deny scope or unknown ID before source reads; validate reviewed
source identities before rendering. Missing, changed or known superseded sources
require review; no silent re-pinning or fallback to an old snapshot as current.

## Scope and five acceptance checks

Render compact copy-ready Markdown with what the owner accepted, when and within
what limits, what evidence supports with direct locators and observer distinctions,
and what remains unresolved or needs a new assignment. The owner reviews and
pastes it manually. No automatic chat access or messaging, whole-repository
indexing, arbitrary paths, runtime stores, model calls or new dependencies.

1. The known ID produces a compact, repeatable handoff whose material claims trace to registered sources.
2. Preserve separate procedure and result approvals, distinguish reviewed evidence from independent execution, and state that I4 remains closed with limitations and independent human reproduction is unmet.
3. Denied scope or an unknown ID blocks before source reads. Missing, changed or known superseded sources require review; a pinned snapshot must not be presented as current authority.
4. In one owner-mediated fresh chat, using only the pasted handoff, the chat correctly identifies accepted scope, evidence limits and approval needed before further work. This tests handoff usefulness and does not pass the reproduction gate.
5. Existing records, stores, approvals and evidence remain unchanged by implementation and lookup; this authorized MASTER recording is not lookup output or a source rewrite by the tool.

## Budget and stop conditions

90 shared active minutes including implementation, checks, Verification, manual
walkthrough and reporting. Checkpoint 45; initial evidence by 60; stop at 90.
Conservative MASTER charge 4 minutes for review/registration/recording/verification;
at most 86 remain less unrecorded effort. Zero application AI, model metadata or
external service calls. The manual fresh-chat walkthrough is separate from application
execution. Stop at completion, the cap, unresolved source authority, sensitive or
out-of-scope content, preservation mismatch, or any need for broader indexing,
integration or dependencies. No implementation, chat dispatch or Git delivery in MASTER.
