# Docker permission-context01 — token read; membership unknown

12 November2026. Direct owner read-only permission-context approval relayed by
MASTER. Two exact projected helper queries, no retries/elevation/workaround.
Reviewed decoder identity verified; existing bounded capture wiring reused. New
helper source:Development/docker_permission_context_01.py, SHA256
d7c9073b73194ee224ca73f060012d7f55a4ae84e8eff4ba6d516343b35be2ec.

## Actual observations and qualifications

Identity/token helper:exit0,3.263648300s,264 combined bytes. Current owned helper
WindowsIdentity name/user SID read successfully and preserved in PRIVATE local
evidence, not included in this sharing derivative. This is the query helper's
current effective identity/token, not proof that every parent/other process has
identical token/context. No general user/group enumeration or admin-role inference.

Actual GetTokenInformation(TokenElevation,class20):token_elevated FALSE.
Actual TokenIntegrityLevel(class25):integrity SID S-1-16-4096. Both read outcomes
read; token_read_error null. One elevation call and integrity sizing+read calls
(three token information calls), using current identity's existing token handle.
Existing .NET Add-Type declared the two-parameter-set Windows API import; no new
dependency/install, privilege adjustment or endpoint-open API. No admin-group test
was used to infer elevation. No process commandline/path/environment inspected.

Docker-users helper:exit2,6.882259700s,179 combined bytes. Exact Get-LocalGroup name
docker-users returned query_failed; its detailed cause was deliberately not retained.
Group presence UNKNOWN; current-user direct SID membership UNKNOWN. Membership
subquery was not reached after group lookup failure. No conclusion of not_found,
access denial or not_member is supported. Other members/unrelated groups were not
persisted. Identity read for targeting this same current SID is private as above.

Pipe ACL:SKIP_NOT_PERMITTED. No Get-Acl/CreateFile/GetNamedSecurityInfo, pipe open,
pipe connect or named-pipe/network probe attempted. Usual ACL methods can open the
endpoint; no permission to do so was inferred. ACL/owner/ACE information UNKNOWN.

Both helpers within10s/16KiB individually, both stdout AND stderr decoded, stderr0,
no bound/helper/reader error. Token capture_success true; group capture_success
false correctly reflects exit2/query failure, not silently treated successful from
stdout alone. Two helper queries, no follow-up. UTC interval:
2026-11-12T17:37:49.061547+00:00 to2026-11-12T17:37:59.212327+00:00.

These observations do NOT establish why Docker named-pipe access was denied.
Token/elevation/integrity alone is not pipe-ACL or access-causation proof; group
membership and ACL remain unknown. No attribution to a specific sandbox/policy/
group/administrator condition. Docker/daemon/Desktop/AnythingLLM readiness remains
unqualified. Do not elevate, change membership, probe a pipe or restart anything
based on this result without a separately scoped decision.

## Private originals and preservation

Exact account name/SID and raw projected identity records are preserved at
.local/project-local/skarva-development/anythingllm-integration-1/private-evidence/docker-permission-context-01 (ignored private Development evidence).
Original raw files were moved byte for byte, not deleted/rewritten; private hashes
recorded in result.json. Only redacted derivatives remain under this sharing
folder. Do NOT automatically publish private originals or restore those fields to
shared manifests. Original bytes must be reviewed locally by the owner as needed.
No unrelated identity/membership data, raw error objects or credentials retained.

- claimed.json: SHA256 39479b46cfceb631cde969626b2654db07d4492caa498ffac02001ae0a22d94e
- result.json: SHA256 ba56af15da73703ffcc9680297916563f51419fa89e714822359063d4835d625
- identity-token-stdout.json: SHA256 036b4800223201ca034665f277cd51e228d1af332b9f1363c411b94a82e3a5de
- docker-users-stdout.json: SHA256 c86c9079a94d745b24c5e1eb6ae2e24c429d28af97e0af12b170e6355fe739fe

Prior failed captures and both I8 pins rechecked unchanged. This author changed no
application/shared source, progress, group/token permission, service/configuration,
container/image, frontend, CSV/I13 approval/fence or historical store. No Docker/
process/service status commands, appHTTP/model/network/Git action. Historical
Docker storage/.env/DB not read or hashed; background startup/autostart writes from
earlier owner-approved Desktop launch remain UNKNOWN, not claimed absent.

## Time and stop

Start12:37:48 Toronto; recording2026-11-12T12:40:39.484853-05:00. Charge4 active minutes
including1-minute closing allowance, within5m. Carry137 ->141/480 known PLUS
unresolved prior preparation, before further MASTER/Verification effort. Cap
unchanged; no checkpoint-compliance/reset or extra hours/owner-effort estimate.
No model waiting. Stop after this one-pass snapshot for review. No escalation,
group change, ACL endpoint open, retry or automatic next diagnostic/integration.
