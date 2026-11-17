# Independent exact-source preactivation review — 15 November 2026

Disposition: BLOCKED before activation. No verification-release.json issued.
Reviewed manifest SHA256 eb0741c0564af51dc3da8fee0d37dd0bf1dad209e92cc689ec145fc525099815;
all19 source-manifest file hashes independently match. This review applies only
to those exact bytes. No runtime, tests, sockets, Docker or application was run.

## Blocking finding: shutdown can miss a newly spawned owned CLI

In code/relay.py, child() calls Popen before children.add(p). Children.stop() merely
snapshots the current registry and has no closed/admission state. Server handlers
are daemon threads; server_close() does not wait for those handlers to finish.
At shutdown, a handler can be between validation/Popen/registration when stop()
takes its snapshot. The snapshot can be empty (or omit that child), report true,
and allow relay exit while an untracked Windows Docker CLI has been spawned.
The Linux client alarm bounds its payload but does not prove Windows CLI exit.
Controller container cleanup likewise does not establish host child cessation.

Before activation, make shutdown close child admission atomically with spawn/
registration, and account for already-admitted handlers before final exit proof.
Add a deterministic fake interleaving check that shutdown cannot report confirmed
exit while a concurrent spawn is omitted. Existing timeout/disconnect tests cover
registered children, not this shutdown race. This is a narrow lifecycle correction,
not authority to redesign the relay or broaden the trial.

## Other selected findings and limits

Fixed Docker executable/full container ID argv with shell=False, fixed in-container
HTTP127.0.0.1:3001, exact GET allowlist, zero body/POST/chat/generation, origin/Host
checks, header filtering and CRLF rejection are present. Target proof checks
created ID/image/user/read-only/network/running/no published bindings. Response
bytes/cookies are buffered and framed, not realtime streamed. Finite caps and
Linux alarm are present; actual OS deadlines/cleanup and actual page access remain
unverified. Source instrumentation is not stock deployment or a general sandbox.

Read controller/client/relay/policy/launch-plan/routes and fake test source plus
preactivation-readiness. Retained offline-final reports12 passing author fake
checks; original10 is historical/overlapping, not22 independent tests. No rerun.
No current resource/PID or runtime availability is inferred from absent activation
records. No private state was inspected. Whole-system preservation and end-to-end
page/Skarva workflow acceptance are outside this static review.

## Charge and stop

Started17:28:33 UTC/12:28:33 Toronto. Charge2 conservatively rounded active minutes
including report/handoff. Prior acknowledgment1 + this review2 =3/6 shared review
minutes charged;3 remain for correction/evidence review, not a renewal. MASTER
consolidates overall carry with author/coordination effort. Earlier unknown effort
remains separate. Only this review record was written; no pass gate, source edit,
activation or Git operation. Stop for the narrow lifecycle correction/fresh freeze.
