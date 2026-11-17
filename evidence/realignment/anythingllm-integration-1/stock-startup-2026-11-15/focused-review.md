# Focused stock-startup configuration review — 15 November 2026

Verdict: BLOCKED before probe or stock activation. This is one bounded Design-role source review, assigned by MASTER under the owner's 15 November stock-baseline authorization. It is not a runtime or browser result, architecture acceptance or permission to repair.

Owner: human project owner; reviewer: focused independent Design-role reviewer. Inputs: AGENTS.md, README.md, current stock-startup release in progress/README.md, work-management track boundaries, and the exact candidate files below. Allowed actions: read sanitized source/configuration and write this report only. No Docker, runtime, network, Git or private environment inspection occurred. Stop: essential enforcement gaps or three active minutes, including reporting.

## Exact inspected identities

Image: sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc.
Source root: .local/project-local/skarva-development/anythingllm-integration-1/stock-startup-20261115/.

- plan.json SHA256 5380ddee46cc14afd2a7464bc7a85168b778dc27bb2ac0105440dc9ad82a83da
- commands.json SHA256 6bd16fc24f88cb4a33e88d4bdebec0459ea691fb27f2c5fdd0e47c9b3a06c4ca
- prerequisite.cjs SHA256 f2f0b93567a543253151c4307a2fb8e02c9caa0108864b7dc35e22087378ff85
- evidence-directory config-template.txt SHA256 55c93048374c8fe9f8b49b4cf5dcf6ddd7d144bc9fc4e7f94c50371e2723f328

Hashes calculated by reviewer. preparation-identities.json agrees with plan hash and records claimed initial environment hash e0cfc01260b1d2219125efef343d79a5acdbddb59c7a2e8b861357e41745077d; that private file was deliberately not opened or independently hashed. Claimed review-freeze.json was absent when read and directory-listed. Thus a complete frozen identity manifest was not available for this review.

## Findings

1. BLOCKING: command remove_network targets a name, while start/stop/remove container use a captured-ID placeholder. Network creation returns an ID that must be retained and ownership correlated before cleanup. An earlier absence check alone does not bind later name-based deletion to a proved-owned object.
2. BLOCKING: the provided prerequisite script checks file presence/access and a loose occurrence of the word offline in an npm definitions asset. That does not qualify the invoked npm/npx implementation, stock entrypoint invocation, or Prisma's own no-download behavior during generate. npm offline alone does not establish that every stock dependency-fetch route fails closed. Exact local engine/client compatibility and stock command resolution remain unproven. This is an evidence gap, not a claim that fetching will occur.
3. BLOCKING identity gap: full freeze manifest unavailable; sanitized template hash differs from the claimed initial private configuration hash. This may be formatting, but exact equivalence was not evidenced. No secret inspection is requested; a safe preparation-time equivalence attestation and frozen bindings are needed.
4. Source positives: fixed image and --pull=never; stock create has no entrypoint override, UID1000, dropped capabilities/no-new-privileges, direct 127.0.0.1:3002:3001 publication, named bridge, only proposed fresh state/environment binds, no relay/Skarva mount, no explicit provider/model/key fields. Actual freshness and inherited image defaults were not verified here. No claim that provider defaults/model connections are absent from the image follows.
5. Probe source uses fs/path only with network none, nonroot and no app imports or npm/npx execution; writes/deletes one synthetic storage scratch file. This supports the probe's bounded purpose, without establishing successful execution. Plan bounds readiness GETs and browser window, forbids chat/upload/provider/model tests and limits interface creation to one empty fictional workspace if needed. Owner accepts stock background services and ordinary bridge; zero outbound is not asserted.

Checks actually performed: read the listed records/source and calculate four SHA256 hashes. No test rerun, probe, app launch, browser check, live state query or private .env read. Filesystem accessibility checks in the source are planned checks only.

Next action: MASTER receives these bounded blockers; Implementation may supply a corrected, fully frozen candidate and decisive local-only prerequisite evidence only within existing authority and remaining budget. No activation follows from this report. Historical relay remains stopped; existing evidence preserved. Reviewer stops at assignment boundary, with no further review/repair assumed.

New actual effort: 3 rounded active minutes TOTAL including orientation, exact review and this report; waiting excluded. This replaces the review reservation once.
