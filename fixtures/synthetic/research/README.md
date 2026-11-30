# Research fixtures (fictional only)

Reviewed fictional report files for the research-reuse tests (30 Nov 2026). All names, places, numbers and
sources are invented. None of them holds real Wishplay, patient or personal data.

| File | Topic key | Role |
|---|---|---|
| `alpha.json` | `alpha` | Seeded approved, fresh (review_by +90 days). Reuse with no AI call. |
| `beta.json` | `beta` | Seeded approved with a back-dated clock, so it is past review_by (stale). Search cutoff 2026-07-15. |
| `gamma.json` | `gamma` | Seeded approved then revoked. Contains `ZEBRA-REVOKED-7731`, which must never appear in a reply or log. |
| `epsilon.json` | `epsilon` | Seeded as a DRAFT only. Never reused. |
| `cognitive-decline-screening.json` | `cognitive decline screening` | Seeded approved, fresh. `research cognitive decline tests` must NOT match it. |
| `zeta.json` | `zeta lantern yields` | Not seeded. Register and approve it by hand (register-research, approve-research). |
| `omega.json` | `omega` | Not seeded. Contains the confidential marker on purpose: register-research must refuse it. |
| `wishplay-wishlist-reminders.json` | `wishplay wishlist reminder timing` | Not seeded. Realistic but invented Wishplay topic for the Production demo (register + approve there). |
| `bad/empty.json`, `bad/not-json.txt`, `bad/incomplete.json` | – | Must be refused with RESEARCH_FILE_EMPTY, RESEARCH_FILE_NOT_JSON, RESEARCH_FILE_INCOMPLETE. |

There is no `delta` file on purpose (the "no record" case).

`seed-research-fixtures` (runner command, Development and Testing only, empty research.sqlite3 only) loads
alpha, beta, gamma, epsilon and cognitive decline screening in the states above.
