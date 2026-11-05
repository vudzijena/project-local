"""Read-only lookup of one reviewed decision for manual handoff."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
DECISION_ID = "i7-acceptance"
DECISIONS = Path("docs/architecture/decisions.md")
EVIDENCE = Path("evidence/increment-7/reviewed-evidence.json")
REVIEW_REQUIRED = "Source missing, changed, or superseded; review required. No handoff rendered."


class LookupBlocked(Exception):
    pass


def reviewed_bytes(relative, length, sha256):
    path = ROOT / relative
    try:
        if path.resolve(strict=True) != path or not path.is_file():
            raise LookupBlocked(REVIEW_REQUIRED)
        with path.open("rb") as stream:
            data = stream.read(length + 1)
    except (OSError, RuntimeError):
        raise LookupBlocked(REVIEW_REQUIRED) from None
    if len(data) != length or hashlib.sha256(data).hexdigest() != sha256:
        raise LookupBlocked(REVIEW_REQUIRED)
    return data


def lookup(actor, decision_id):
    if actor != "alice":
        raise LookupBlocked("Denied: missing or unauthorized fictional profile.")
    if decision_id != DECISION_ID:
        raise LookupBlocked("Unknown decision ID.")

    # Pin the current record, including the reviewed closeout and I8 scope append.
    # The delivered acceptance passage alone is not a current-authority check.
    reviewed_bytes(DECISIONS, 32374, "024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a")
    data = json.loads(reviewed_bytes(EVIDENCE, 2782,
                                    "b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed"))
    return render(data)


def render(data):
    boundaries = data["approval_boundaries"]
    owner = data["owner_walkthrough"]
    author = data["author"]
    verification = data["verification"]
    reported = " ".join(owner["reported"])
    unrecorded = "; ".join(owner["unrecorded"])
    return f"""## Project Local handoff: I7 acceptance

**Context only.** The repository is authoritative. This handoff grants no execution authority, new artifact approval, or delivery release.

- **Owner decision ({data['date']}):** {data['scope']}. Source: `{DECISIONS.as_posix()}`, "Increment 7 accepted within scope", bytes [29880,30783).
- **Procedure approval:** {boundaries['procedure']}
- **Result approval:** {boundaries['result']} Procedure approval and approval of one result do not approve another result. Source for both: `{EVIDENCE.as_posix()}` at `/approval_boundaries`.
- **Owner-reported walkthrough:** {reported} Unrecorded: {unrecorded}. Source: reviewed evidence `/owner_walkthrough`.
- **Author tests:** {author['passed']} passed on retest, with simulated procedure and result approvals. {author['initial_failure']} Source: reviewed evidence `/author/passed`, `/author/approvals`, `/author/initial_failure`.
- **Verification:** Independently checked {', '.join(verification['independent_checks'])}. {verification['execution']} This was evidence review, not independent execution. Source: reviewed evidence `/verification`.
- **Limits and next gate:** {data['limits'][0]} {data['limits'][1]} No broader qualification follows. Further work needs a fresh explicit owner assignment and authorization. Source: acceptance passage and reviewed evidence `/limits`.
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor", help="Fictional profile for the local scope check")
    parser.add_argument("decision_id", help="Registered decision ID")
    args = parser.parse_args(argv)
    try:
        handoff = lookup(args.actor, args.decision_id)
    except LookupBlocked as error:
        print(f"Blocked: {error}", file=sys.stderr)
        return 1
    print(handoff, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
