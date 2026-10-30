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
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Increment 1: explicit substitute or bounded live loopback")
    parser.add_argument("--actor", required=True, help="trusted operator selects fictional alice or denied bob")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--substitute", action="store_true", help="use deterministic fixture, never a model")
    mode.add_argument("--live", action="store_true", help="explicit owner-released single live attempt")
    mode.add_argument("--release", choices=(QWEN25_RELEASE_ID,), help="fixed offline real-result lifecycle; never generation")
    parser.add_argument("--live-state", type=Path, help="separate live-* state directory under increment-1")
    commands = parser.add_subparsers(dest="command", required=True)
    request = commands.add_parser("request")
    request.add_argument("--kind", default="summary")
    commands.add_parser("preflight")
    for command in ("review", "repeat", "status", "revoke", "approve"):
        sub = commands.add_parser(command)
        sub.add_argument("id")
        if command == "approve":
            sub.add_argument("--source-sha256", required=True)
            sub.add_argument("--artifact-sha256", required=True)
            sub.add_argument("--expires", required=True)
            sub.add_argument("--confirm", required=True)
    args = parser.parse_args(argv)
    app = None
    try:
        # Fail denied profiles before even opening metadata.
        if args.actor != "alice":
            raise Blocked("Denied: missing or unauthorized fictional profile.")
        context_row = None
        if args.release:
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
        if not args.release and args.command in ("review", "approve", "repeat", "status", "revoke"):
            row = app.row(args.actor, args.id)
            if json.loads(row["binding"]).get("client", "").startswith("live-ollama-"):
                raise Blocked("Real results require their explicit offline release context.")
        if args.command == "request":
            result = app.request(args.actor, args.kind)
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
