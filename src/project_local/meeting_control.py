"""Offline synthetic-operator control plane. No model client or listener."""
import argparse
import json
from pathlib import Path
from .app import Blocked
from .meeting_coordinator import Coordinator, DEVELOPMENT, parse_json


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    register = commands.add_parser("register")
    register.add_argument("--id", required=True)
    register.add_argument("--revision", required=True, type=int)
    register.add_argument("--source", required=True)
    register.add_argument("--rubric", required=True)
    register.add_argument("--format", choices=("notes-v1", "structured-facts-v1"), default="notes-v1")
    register.add_argument("--confirm", required=True)
    commands.add_parser("workflow-review")
    approve = commands.add_parser("workflow-approve")
    approve.add_argument("--sha", required=True)
    approve.add_argument("--expires", required=True)
    approve.add_argument("--confirm", required=True)
    commands.add_parser("workflow-revoke")
    intent = commands.add_parser("intent-review")
    intent.add_argument("--source-id", required=True)
    intent.add_argument("--revision", required=True, type=int)
    transport = commands.add_parser("transport-authorize")
    transport.add_argument("--id", required=True)
    transport.add_argument("--source-id", required=True)
    transport.add_argument("--revision", required=True, type=int)
    transport.add_argument("--expires", required=True)
    transport.add_argument("--confirm", required=True)
    for name in ("review", "revoke"):
        command = commands.add_parser(name)
        command.add_argument("--id", required=True)
    command = commands.add_parser("approve")
    for field in ("id", "source-sha", "artifact-sha", "context-sha", "expires", "confirm"):
        command.add_argument("--" + field, required=True)
    args = parser.parse_args(argv)
    c = Coordinator()  # No I/O, transport, counter or live capability.
    try:
        from .meeting_coordinator import permission
        permission(args.actor)
        if args.command == "register":
            def checked_file(value):
                path = Path(value).absolute()
                inbox = DEVELOPMENT / "inbox"
                if path.resolve() != path or not path.is_relative_to(inbox) or not path.is_file():
                    raise Blocked("REVIEWED_SYNTHETIC_INBOX_REQUIRED", code="REVIEWED_SYNTHETIC_INBOX_REQUIRED")
                return path
            rubric_path = checked_file(args.rubric)
            if rubric_path.stat().st_size > 8192:
                raise Blocked("RUBRIC_LIMIT", code="RUBRIC_LIMIT")
            rubric = parse_json(rubric_path.read_bytes())
            def source_loader():
                with checked_file(args.source).open("rb") as stream:
                    return stream.read(65537)
            result = {"source_sha256": c.register(args.actor, args.id, args.revision, source_loader, rubric,
                        synthetic_confirmation=args.confirm, source_format=args.format)}
        elif args.command == "workflow-review":
            result = c.workflow_review(args.actor)
        elif args.command == "workflow-approve":
            c.approve_workflow(args.actor, args.sha, args.expires, args.confirm)
            result = {"workflow": "approved", "mode": "SIMULATED"}
        elif args.command == "workflow-revoke":
            c.revoke_workflow(args.actor)
            result = {"workflow": "revoked"}
        elif args.command == "intent-review":
            result = c.intent_review(args.actor, args.source_id, args.revision)
        elif args.command == "transport-authorize":
            c.authorize(args.actor, args.id, args.source_id, args.revision, args.expires, args.confirm)
            result = {"transport": "authorized", "mode": "SIMULATED", "ceiling": 1}
        elif args.command == "review":
            result = c.review(args.actor, args.id)
        elif args.command == "approve":
            result = c.approve(args.actor, args.id, source_sha=args.source_sha, artifact_sha=args.artifact_sha,
                               context_sha=args.context_sha, expires=args.expires, confirmation=args.confirm)
        else:
            result = c.revoke(args.actor, args.id)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
        return 0
    except (Blocked, OSError, ValueError):
        print('Blocked: control operation not admitted; no automatic retry.')
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
