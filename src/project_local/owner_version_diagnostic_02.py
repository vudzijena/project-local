"""Owner-context version launcher; PREPARATION ONLY until separately released."""

import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import re
import sys
import time

from .app import Blocked, ROOT, expiry
from . import ollama

IDENTITY = "increment-13-owner-version-diagnostic-2026-11-10-02"
BASE = ROOT / ".local/project-local/increment-13"
PRODUCTION = BASE / "owner-version-diagnostic-2026-11-10-02"
TESTS = BASE / "preparation-tests"
META_LIMIT = 8192


def permission(actor):
    if actor != "alice":
        raise Blocked("Denied: unauthorized fictional profile.")


class DiagnosticPaths:
    def __init__(self, root=PRODUCTION):
        self.root = Path(root).absolute()
        if self.root.resolve() != self.root or (self.root != PRODUCTION and not self.root.is_relative_to(TESTS)):
            raise Blocked("Unassigned or redirected diagnostic root.")
        self.simulated = self.root.is_relative_to(TESTS)

    def file(self, name):
        if name not in ("authorization.json", "claimed.json", "result.json", "response.bin", "exception.json"):
            raise Blocked("Unassigned diagnostic member.")
        path = self.root / name
        if path.resolve() != path:
            raise Blocked("Redirected diagnostic path.")
        return path


def json_bytes(value):
    data = json.dumps(value, sort_keys=True).encode("utf-8")
    if len(data) > META_LIMIT:
        raise ollama.CaptureError("Sanitized metadata exceeds bound.", code="EVIDENCE_SIZE_LIMIT")
    return data


def write_json(path, value):
    ollama.evidence_write(path, json_bytes(value), META_LIMIT, "DIAGNOSTIC_CAPTURE_FAILED")


def validate_authorization(paths):
    if not paths.root.is_dir():
        raise Blocked("Existing explicit diagnostic authorization required.")
    for name in ("claimed.json", "result.json", "response.bin", "exception.json"):
        path = paths.file(name)
        if path.exists() or path.is_symlink():
            raise Blocked("Diagnostic already claimed/colliding; no retry.")
    with __import__("os").scandir(paths.root) as members:
        if any(member.name != "authorization.json" or not member.is_file(follow_symlinks=False) for member in members):
            raise Blocked("Unexpected diagnostic member; no invocation.")
    try:
        with paths.file("authorization.json").open("rb") as stream:
            raw = stream.read(META_LIMIT + 1)
        if len(raw) > META_LIMIT:
            raise ValueError()
        record = json.loads(raw)
        expected = {
            "diagnostic_id": IDENTITY, "mode": "SIMULATED" if paths.simulated else "LIVE",
            "endpoint": "http://127.0.0.1:11434", "method": "GET", "route": "/api/version",
            "call_limit": 1, "deadline_seconds": 10, "body_limit": 131072,
            "metadata_limit": META_LIMIT, "exception_nodes": 4,
            "authority": record["authority"], "expires": record["expires"],
        }
        if (json.dumps(record, sort_keys=True) != json.dumps(expected, sort_keys=True) or
                not isinstance(record["authority"], str) or not record["authority"].strip()
                or not 0 < len(record["authority"]) <= 1024 or
                not isinstance(record["expires"], str) or expiry(record["expires"]) <= datetime.now(timezone.utc)):
            raise ValueError()
    except (OSError, ValueError, KeyError, TypeError):
        raise Blocked("Missing or invalid diagnostic authorization.") from None
    return hashlib.sha256(raw).hexdigest()


def run(actor, *, paths=None, live_enabled=False, exchange=None):
    permission(actor)  # Before path/content inspection or a connection.
    if not live_enabled and exchange is None:
        raise Blocked("Version diagnostic is OFF; separate execution release required.")
    paths = paths if paths is not None else DiagnosticPaths()
    if exchange is not None and not paths.simulated:
        raise Blocked("Fake diagnostic injection requires preparation-tests.")
    if live_enabled and paths.simulated:
        raise Blocked("Live diagnostic cannot use test state.")
    if (ollama.HOST, ollama.PORT) != ("127.0.0.1", 11434):
        raise Blocked("Fixed diagnostic endpoint identity changed.")
    authorization_sha = validate_authorization(paths)
    # Exclusive durable fence precedes the only application invocation.
    write_json(paths.file("claimed.json"), {
        "diagnostic_id": IDENTITY, "mode": "SIMULATED" if paths.simulated else "LIVE",
        "authorization_sha256": authorization_sha, "claimed_at": datetime.now(timezone.utc).isoformat(),
        "method": "GET", "route": "/api/version", "call_limit": 1,
    })
    response_metadata = None
    exception_sha = None
    events = set()

    def capture(event, value):
        nonlocal response_metadata, exception_sha
        if event in events:
            raise ollama.CaptureError("Duplicate diagnostic capture.", code="DIAGNOSTIC_CAPTURE_FAILED")
        events.add(event)
        if event == "response":
            response_metadata = value["metadata"]
            json_bytes(response_metadata)
            ollama.evidence_write(paths.file("response.bin"), value["raw"], 131072, "DIAGNOSTIC_CAPTURE_FAILED")
        elif event == "exception":
            data = json_bytes(value)
            ollama.evidence_write(paths.file("exception.json"), data, META_LIMIT, "DIAGNOSTIC_CAPTURE_FAILED")
            exception_sha = hashlib.sha256(data).hexdigest()
        else:
            raise ollama.CaptureError("Unknown capture event.", code="DIAGNOSTIC_CAPTURE_FAILED")

    invoke = exchange if exchange is not None else ollama.exchange
    started = time.monotonic()
    outcome = {"diagnostic_id": IDENTITY, "mode": "SIMULATED" if paths.simulated else "LIVE",
               "application_invocations": 1, "execution_context": "owner-reported ordinary nonadmin PowerShell outside Codex; not independently verified", "authority": "Diagnostic only; no generation/result approval"}
    try:
        result, metadata = invoke("GET", "/api/version", timeout=10, diagnostic=capture)
        version = result.get("version")
        safe_version = version if isinstance(version, str) and re.fullmatch(
            r"[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}(?:[-+][A-Za-z0-9._-]{1,32})?", version) else "unknown"
        outcome.update(status="response_received", version_if_safe=safe_version, network=metadata)
    except Exception as error:
        outcome.update(status="unresolved", capture_failure=isinstance(error, ollama.CaptureError),
                       error=ollama.sanitized_exception(error))
    outcome.update(elapsed_seconds=time.monotonic() - started, response=response_metadata,
                   exception_sha256=exception_sha, retry=False, worker_cessation="UNKNOWN")
    write_json(paths.file("result.json"), outcome)
    return outcome


EXPECTED_SOURCES = {'src/project_local/ollama.py': 'efb57edd1b3669ac9288a0fe97f02b7b193bd45e72d27f267ed214694dd685b1', 'src/project_local/version_diagnostic.py': '7904834ef1d7b3143c2a074c0e11d20d81182976981270962b7dc21d14d4dfec', 'src/project_local/app.py': 'e9c443449e1929fd4b909ef77868e5056a9e247ddd6bb8cc2599facd554c0601', 'src/project_local/client.py': 'd4129a876345de76c37be632f24a02e783f768084ae9fb44b636b0bc3dee1bb6', 'docs/architecture/decisions.md': '024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a', 'evidence/increment-7/reviewed-evidence.json': 'b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed'}


def offline_checks():
    if sys.version_info < (3, 11) or Path.cwd().resolve() != ROOT:
        raise Blocked("Existing Python3.11+ and exact repository working directory required.")
    for relative, expected in EXPECTED_SOURCES.items():
        path = ROOT / relative
        if path.resolve() != path or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise Blocked("Source/pin identity mismatch; no workaround.")
    paths = DiagnosticPaths()
    if paths.root.exists() or paths.root.is_symlink():
        raise Blocked("Owner diagnostic path already exists; no retry.")
    if not paths.root.parent.is_dir() or paths.root.parent.resolve() != paths.root.parent:
        raise Blocked("Missing or redirected parent; no automatic setup.")
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-execute", action="store_true")
    parser.add_argument("--confirm", default="")
    args = parser.parse_args(argv)
    if not args.owner_execute or args.confirm != "ONE VERSION GET ONLY":
        print("OFF: separate owner execution release and exact confirmation required.")
        return 1
    try:
        paths = offline_checks()
        paths.root.mkdir(exist_ok=False)
        recorded = datetime.now(timezone.utc)
        write_json(paths.file("authorization.json"), {
            "diagnostic_id": IDENTITY, "mode": "LIVE",
            "endpoint": "http://127.0.0.1:11434", "method": "GET", "route": "/api/version",
            "call_limit": 1, "deadline_seconds": 10, "body_limit": 131072,
            "metadata_limit": META_LIMIT, "exception_nodes": 4,
            "authority": "Owner explicit command after separate execution release; owner-reported ordinary nonadmin PowerShell outside Codex; no retry or generation approval",
            "expires": (recorded + timedelta(minutes=30)).isoformat(),
        })
        result = run("alice", paths=paths, live_enabled=True)
    except (Blocked, OSError, ValueError, ollama.TransportError):
        print("STOP: prerequisite/state/capture failure; preserve files, no retry or workaround.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "response_received" else 1


if __name__ == "__main__":
    sys.exit(main())
