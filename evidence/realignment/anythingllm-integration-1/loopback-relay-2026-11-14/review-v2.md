# Independent V2 preactivation review — 15 November 2026

PASS_PREACTIVATION for exact manifest
2e9e8e273046d20b58c05470db5546118c9615566b6ef7347e089a7c23a0771b.
All19 source entries independently rehashed and match. Compared against V1 manifest:
only code/relay.py, controller.py and test_relay.py changed. Original BLOCKED review
remains preserved; this finding supersedes its race blocker only for these V2 bytes.

Children.spawn now holds the registry lock across admission check, Popen and
registration. stop closes admission and takes its snapshot under that same lock.
Thus shutdown cannot omit a spawn in progress or admit a late child after closure.
Admitted handler count is tracked before thread dispatch and decremented in finally;
bounded drain is included in final confirmation. Incomplete drain produces false,
not a successful exit proof. Controller permits eight seconds for graceful shutdown
and selects the V2 manifest; uncertain cleanup still requires explicit disposition.

Read the two new fake tests: one holds spawn inside the critical section while
shutdown attempts entry, then verifies the child is killed and late spawn rejected;
one checks handler-drain accounting. Retained offline-v2.txt reports14 author-run
fake checks passing. I did not rerun tests or execute/import application code.
The drain test is narrow; complete real OS scheduling/failure coverage is not claimed.

V1's fixed full-ID Docker argv, fixed loopback destination, GET-only route policy,
body/header/response bounds, no chat/generation/approval and instrumentation limits
remain the reviewed scope. These source checks do not establish current container
absence/ownership, process cessation, page availability or browser success. Before
conditional activation, Implementation must establish actual resource facts and
bind the exact newly owned full ID; a timed-out query is not absence.

This gate is independent source review, NOT human result approval, runtime success,
general privacy qualification or authority beyond the owner's first-page relay slice.
No Docker/runtime/network/model/browser/test/Git operation occurred in this review.
Only this report and verification-release.json were written. No old evidence,
source, progress or private state was changed.

Started17:41:12 UTC/12:41:12 Toronto. Charge2 conservatively rounded new active minutes
including report/gate/handoff, within the three-minute preactivation limit. This is
inside the newly owner-authorized30-minute continuation, not a renewed300 budget;
prior review charges remain historical and are not charged again. At least one of
the four newly allocated Verification minutes is reserved for final evidence review.
MASTER consolidates actual new deltas against the supplied170/300 prior booking.
Stop after this exact-source gate; Verification performs no activation.
