"""I9 fixed synthetic CSV export and inspection-only restore."""

import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
from tempfile import TemporaryDirectory
from uuid import UUID

WORK = Path(__file__).resolve().parents[2] / ".local/project-local/increment-9"
SOURCE = "source-task"
PACKAGE = "package"
RESTORED = "restored"
MANIFEST = "manifest.json"
LIMITS = {"source.csv": 65536, "result.csv": 65536,
          "provenance.json": 8192, "approval-history.json": 8192, MANIFEST: 4096}
FORMAT = "project-local-i9-inspection-v1"
RESULT_HASH = "271b1b7d5b4ee6559c0dd4a8369c44ab754d1392e742346a514240f4283b55d0"
BINDING = {
    "actor": "alice", "scope": "alice-only", "purpose": "csv-totals-review",
    "task": "csv-totals", "input_id": "office-v1",
    "source_sha256": "01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d",
    "source_version": "SYNTHETIC-OFFICE-V1", "policy_version": "fictional-alice-csv-only-v1",
    "processor_version": "decimal-csv-totals-v1", "artifact_version": 1,
    "format": "csv", "arithmetic": "Decimal", "processing_route": "ordinary-python-decimal",
    "procedure_id": "csv-totals", "procedure_revision": 1,
    "procedure_sha256": "487f062b62029ec3f98e676072bb1677317d58f43780e6b31931080b77040602",
}


class RestoreBlocked(Exception):
    pass


def permission(actor):
    if actor != "alice":
        raise RestoreBlocked("Denied: missing or unauthorized fictional profile.")


def digest(data):
    return sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def decode(data):
    value = json.loads(data)
    if canonical(value) != data:
        raise RestoreBlocked("Noncanonical package metadata.")
    return value


def identity(data):
    return {"bytes": len(data), "sha256": digest(data)}


def checked_path(path):
    if path.resolve() != path:
        raise RestoreBlocked("Linked or redirected I9 path.")
    return path


def destination(name):
    folder = checked_path(WORK / name)
    if os.path.lexists(folder):
        raise RestoreBlocked("Destination collision; no overwrite.")
    return folder


def publish(folder, files):
    # On Windows os.rename fails when the destination already exists, including
    # an empty directory that appears after our initial collision check.
    if os.name != "nt":
        raise RestoreBlocked("No-replacement publication is scoped to Windows.")
    checked_path(WORK).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".i9-stage-", dir=WORK) as scratch:
        stage = Path(scratch) / "publish"
        stage.mkdir()
        for name, data in files.items():
            with (stage / name).open("xb") as stream:
                stream.write(data)
        stage.rename(folder)


def read_member(folder, name):
    path = checked_path(folder / name)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > LIMITS[name]:
        raise RestoreBlocked("Nonregular or oversized package file.")
    with path.open("rb") as stream:
        data = stream.read(LIMITS[name] + 1)
    if len(data) > LIMITS[name]:
        raise RestoreBlocked("Oversized package file.")
    return data


def manifest_for(files):
    return {"format": FORMAT, "inspection_only": True,
            "files": {name: identity(data) for name, data in files.items()}}


def timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        raise RestoreBlocked("Invalid historical approval timestamp.")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise RestoreBlocked("Historical approval timestamp needs timezone.")
    return result


def verify_payload(files):
    provenance = decode(files["provenance.json"])
    history = decode(files["approval-history.json"])
    task = provenance["task_id"]
    if str(UUID(task, version=4)) != task:
        raise RestoreBlocked("Unexpected task identity.")
    if (canonical(provenance) != canonical({"task_id": task, "binding": BINDING}) or
            digest(files["source.csv"]) != BINDING["source_sha256"] or
            digest(files["result.csv"]) != RESULT_HASH):
        raise RestoreBlocked("Unregistered synthetic bytes or provenance.")
    approval = history["result_approval"]
    expected = dict(BINDING, approver="alice", artifact_sha256=RESULT_HASH,
                    approved_at=approval["approved_at"], expires=approval["expires"])
    if (canonical(history) != canonical({"task_id": task, "status_at_export": "approved",
                                        "result_approval": expected}) or
            timestamp(approval["approved_at"]) >= timestamp(approval["expires"])):
        raise RestoreBlocked("Unexpected historical result approval.")
    return provenance, history


def export_result(actor, reviewed_artifact_hash):
    permission(actor)
    target = destination(PACKAGE)
    if reviewed_artifact_hash != RESULT_HASH:
        raise RestoreBlocked("Supply the reviewed SHA-256 of the registered office result.")
    from .app import Blocked
    from .restore_source import ExportSourceApp

    try:
        with closing(ExportSourceApp(WORK / SOURCE, readonly=True)) as app:
            app.db.execute("BEGIN")
            rows = app.db.execute("SELECT id FROM requests LIMIT 2").fetchall()
            if len(rows) != 1:
                raise RestoreBlocked("Expected exactly one disposable task.")
            task = rows[0]["id"]
            row = app.row(actor, task)
            if row["status"] != "approved" or not row["approval"]:
                raise RestoreBlocked("A separately reviewed and approved result is required.")
            checked_path(app.artifact(task))
            review = app.review(actor, task)
            files = {
                "source.csv": review["source"].encode("utf-8"),
                "result.csv": review["draft"].encode("utf-8"),
                "provenance.json": canonical({"task_id": task, "binding": review["provenance"]}),
                "approval-history.json": canonical({"task_id": task, "status_at_export": row["status"],
                                                   "result_approval": json.loads(row["approval"])}),
            }
            verify_payload(files)
    except Blocked as error:
        raise RestoreBlocked(str(error)) from None
    files[MANIFEST] = canonical(manifest_for(files))
    if any(len(data) > LIMITS[name] for name, data in files.items()):
        raise RestoreBlocked("Export exceeds package bounds.")
    publish(target, files)
    return {"status": "exported", "manifest_sha256": digest(files[MANIFEST]),
            "source_sha256": BINDING["source_sha256"], "artifact_sha256": RESULT_HASH,
            "original_expiry": json.loads(files["approval-history.json"])["result_approval"]["expires"]}


def restore(actor, reviewed_manifest_hash):
    permission(actor)
    target = destination(RESTORED)
    if not isinstance(reviewed_manifest_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", reviewed_manifest_hash):
        raise RestoreBlocked("Supply the separately retained reviewed manifest SHA-256.")
    package = checked_path(WORK / PACKAGE)
    seen = set()
    with os.scandir(package) as entries:
        for entry in entries:
            if entry.name not in LIMITS or not entry.is_file(follow_symlinks=False):
                raise RestoreBlocked("Unexpected package member.")
            seen.add(entry.name)
    if seen != LIMITS.keys():
        raise RestoreBlocked("Missing package member.")
    manifest = read_member(package, MANIFEST)
    if digest(manifest) != reviewed_manifest_hash:
        raise RestoreBlocked("Reviewed manifest digest mismatch.")
    files = {name: read_member(package, name) for name in LIMITS if name != MANIFEST}
    if canonical(manifest_for(files)) != manifest:
        raise RestoreBlocked("Package member identity mismatch.")
    provenance, history = verify_payload(files)
    files[MANIFEST] = manifest
    publish(target, files)
    return {"status": "inspection_only", "approved_reuse_eligible": False,
            "approval_current_validity": "not established", "path": str(target / "result.csv"),
            "csv": files["result.csv"].decode("utf-8"), "artifact_sha256": RESULT_HASH,
            "provenance": provenance, "historical_approval": history}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare", help="Open the existing I7 UI on disposable I9 source state")
    commands.add_parser("export").add_argument("--artifact-sha256", required=True)
    commands.add_parser("restore").add_argument("--manifest-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        permission(args.actor)
        if args.command == "prepare":
            from .restore_source import prepare
            prepare()
            return 0
        if args.command == "export":
            result = export_result(args.actor, args.artifact_sha256)
        else:
            result = restore(args.actor, args.manifest_sha256)
    except RestoreBlocked as error:
        print("Blocked: " + str(error), file=sys.stderr)
        return 1
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError, sqlite3.Error):
        print("Blocked: missing, invalid or inaccessible I9 state; preserve it for review.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
