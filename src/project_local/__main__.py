"""Run from repository root: python -B -m src.project_local --help."""

import argparse
import json
import sqlite3
import sys

from .app import App, Blocked
from .client import SubstituteClient
from .app import WORK
from .ollama import OllamaClient, TransportError, preflight, QWEN25_RELEASE_ID, release_selection
from .lifecycle import Qwen25Context, check_context, check_review
from .csv_totals import CsvApp
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Project Local: controlled summary or registered CSV totals")
    parser.add_argument("--actor", required=True, help="trusted operator selects fictional alice or denied bob")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--substitute", action="store_true", help="use deterministic fixture, never a model")
    mode.add_argument("--live", action="store_true", help="explicit owner-released single live attempt")
    mode.add_argument("--release", choices=(QWEN25_RELEASE_ID,), help="fixed offline real-result lifecycle; never generation")
    mode.add_argument("--task", choices=("csv-totals",), help="registered Decimal CSV task; no AI")
    mode.add_argument("--goal", help="exact supported goal; reuse first, then deterministic route selection")
    mode.add_argument("--checkpoint-csv", action="store_true", help="isolated Windows CSV checkpoint/recovery; no AI")
    parser.add_argument("--input", help="CSV request only: supplies-v1 or malformed-v1; never a file path")
    parser.add_argument("--live-state", type=Path, help="separate live-* state directory under increment-1")
    commands = parser.add_subparsers(dest="command", required=True)
    request = commands.add_parser("request")
    request.add_argument("--kind")
    commands.add_parser("preflight")
    commands.add_parser("recover")
    for command in ("review", "repeat", "status", "revoke", "approve"):
        sub = commands.add_parser(command)
        sub.add_argument("id")
        if command == "approve":
            sub.add_argument("--source-sha256", required=True)
            sub.add_argument("--artifact-sha256", required=True)
            sub.add_argument("--expires", required=True)
            sub.add_argument("--confirm", required=True)
    args = parser.parse_args(argv)
    if args.command == "request" and args.kind is None and args.goal is None and not args.checkpoint_csv:
        args.kind = "csv-totals" if args.task else "summary"
    input_id = "supplies-v1" if args.input is None else args.input
    app = None
    try:
        # Fail denied profiles before even opening metadata.
        if args.actor != "alice":
            raise Blocked("Denied: missing or unauthorized fictional profile.")
        if args.command == "recover" and not args.checkpoint_csv:
            raise Blocked("Explicit recovery requires isolated --checkpoint-csv mode.")
        if args.checkpoint_csv:
            from .checkpoint import Recovery
            if args.live_state is not None or args.command == "preflight":
                raise Blocked("Checkpoint mode permits no live state or runtime metadata.")
            if args.command == "request":
                if args.kind is not None or args.input not in (None, "supplies-v1"):
                    raise Blocked("Checkpoint request permits only fixed supplies-v1, no kind override.")
            elif args.input is not None:
                raise Blocked("Checkpoint lifecycle uses fixed stored input, no override.")
            approval = ({"source_sha": args.source_sha256, "artifact_sha": args.artifact_sha256,
                         "expires": args.expires, "confirmation": args.confirm}
                        if args.command == "approve" else {})
            result = Recovery().execute(args.actor, args.command, getattr(args, "id", None), **approval)
            print(json.dumps(result, indent=2))
            return 0
        if args.goal is not None:
            from . import selection
            if args.live_state is not None or args.command == "preflight":
                raise Blocked("Goal selector allows no runtime metadata or live state.")
            if args.command == "request":
                if args.kind is not None:
                    raise Blocked("Goal selector accepts no request-kind override.")
                result = selection.request(args.actor, args.goal, args.input)
            else:
                if args.input is not None:
                    raise Blocked("Lifecycle uses stored input; no input override.")
                result = selection.lifecycle(args.actor, args.goal, args.command, args.id,
                    source_sha=getattr(args, "source_sha256", None),
                    artifact_sha=getattr(args, "artifact_sha256", None),
                    expires=getattr(args, "expires", None), confirmation=getattr(args, "confirm", None))
            print(json.dumps(result, indent=2))
            return 0
        context_row = None
        if args.input is not None and not args.task:
            raise Blocked("Registered input selection requires the CSV task.")
        if args.task:
            if args.live_state is not None or args.command == "preflight":
                raise Blocked("CSV task permits no live state or runtime metadata calls.")
            if args.command == "request":
                CsvApp.selection(args.kind, input_id)
            elif args.input is not None:
                raise Blocked("CSV lifecycle uses its stored registered input; no override.")
            app = CsvApp(create=args.command == "request",
                         readonly=args.command not in ("request", "approve", "revoke"))
        elif args.release:
            if args.live_state is not None or args.command not in ("review", "approve", "repeat", "status"):
                raise Blocked("Offline release allows only review, explicit approve, repeat or status; no path override.")
            work = release_selection(args.release)[2]
            app = App(work=work, client=Qwen25Context(), existing=True, readonly=args.command != "approve")
            context_row = check_context(app, args.actor, args.id)
        elif args.command == "preflight":
            print(json.dumps(preflight(), indent=2))
            return 0
        elif args.live_state is not None and not args.live:
            raise Blocked("Live state requires explicit --live selection.")
        elif args.live:
            if args.command != "request":
                raise Blocked("This live release enables only one request; review real output before any later action.")
            if args.live_state is None or not args.live_state.resolve().is_relative_to(WORK.resolve()) or not args.live_state.name.startswith("live-"):
                raise Blocked("Separate live-* state directory required.")
            if args.live_state.exists():
                raise Blocked("Live release requires a fresh state directory; no retry.")
            observations = preflight()
            app = App(work=args.live_state, client=OllamaClient(observations))
        else:
            app = App(client=SubstituteClient() if args.substitute else None)
        if not args.release and not args.task and args.command in ("review", "approve", "repeat", "status", "revoke"):
            row = app.row(args.actor, args.id)
            if json.loads(row["binding"]).get("client", "").startswith("live-ollama-"):
                raise Blocked("Real results require their explicit offline release context.")
        if args.command == "request":
            result = (app.request(args.actor, args.kind, input_id)
                      if args.task else app.request(args.actor, args.kind))
        elif args.command == "approve":
            result = app.approve(args.actor, args.id, args.source_sha256,
                                 args.artifact_sha256, args.expires, args.confirm)
        else:
            result = getattr(app, args.command)(args.actor, args.id)
            if args.release and args.command == "review":
                check_review(app, context_row, result)
        print(json.dumps(result, indent=2))
        return 0
    except (Blocked, TransportError, OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        # Do not emit exception details that might contain protected text/paths.
        print(json.dumps({"status": "blocked", "reason": str(error) if isinstance(error, Blocked)
                          else type(error).__name__ + ": inspect local state; no retry"}))
        return 2
    finally:
        if app is not None:
            app.close()


if __name__ == "__main__":
    sys.exit(main())
