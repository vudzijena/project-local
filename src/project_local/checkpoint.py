"""I5: Windows single-task ownership and explicit exact-byte CSV recovery only."""

import csv
import io
import json
import os
import uuid
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from . import csv_totals
from .app import App, Blocked, MAX_BYTES, ROOT, digest

WORK = ROOT / ".local/project-local/increment-5"
CHECKPOINT_VERSION = 1


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


class WriterLock:
    """Kernel-held Windows lock; no PID/timeout based ownership takeover."""

    def __init__(self, folder):
        self.path = folder / ".writer.lock"

    def __enter__(self):
        if os.name != "nt":
            raise Blocked("Checkpoint writer exclusion is released only for Windows.")
        import msvcrt
        self.stream = self.path.open("a+b")
        try:
            if self.path.stat().st_size == 0:
                self.stream.write(b"\0")
                self.stream.flush()
            self.stream.seek(0)
            msvcrt.locking(self.stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            self.stream.close()
            raise Blocked("Task writer active; no new work or recovery permitted.") from None
        return self

    def __exit__(self, *unused):
        import msvcrt
        try:
            self.stream.seek(0)
            msvcrt.locking(self.stream.fileno(), msvcrt.LK_UNLCK, 1)
        finally:
            self.stream.close()


class CheckpointApp(csv_totals.CsvApp):
    """I5-only adapter; callers must hold WriterLock, including during setup."""

    @property
    def state_root(self):
        return WORK

    def __init__(self, work, *, create=False, readonly=False):
        work = Path(work).resolve()
        if not work.is_relative_to(self.state_root.resolve()):
            raise Blocked("Checkpoint adapter cannot open accepted or external state.")
        self.input_id = "supplies-v1"
        fresh = not (work / "state.sqlite3").exists()
        if fresh and (not create or readonly):
            raise Blocked("No existing checkpoint task; no startup recovery.")
        App.__init__(self, work=work, source=csv_totals.INPUTS[self.input_id].path,
                     existing=not fresh, readonly=readonly)
        try:
            if fresh:
                self.db.execute("""CREATE TABLE totals_runs (
                    id TEXT PRIMARY KEY, input_id TEXT NOT NULL,
                    calculations INTEGER NOT NULL, generated_sha256 TEXT)""")
                self.db.execute("""CREATE TABLE checkpoints (
                    id TEXT PRIMARY KEY, metadata TEXT NOT NULL, artifact BLOB NOT NULL,
                    artifact_sha256 TEXT NOT NULL, checkpoint_sha256 TEXT NOT NULL)""")
                self.db.execute("PRAGMA user_version=5")
                self.db.commit()
            elif self.db.execute("PRAGMA user_version").fetchone()[0] != 5:
                raise Blocked("Checkpoint schema mismatch; no migration.")
        except Exception:
            self.close()
            raise

    def binding(self, actor, source):
        return dict(super().binding(actor, source), checkpoint_version=CHECKPOINT_VERSION,
                    recovery_route="supplies-checkpoint-v1")


class Recovery:
    """No I/O on construction. CLI has no caller-selected path/fault hook."""

    app_type = CheckpointApp

    @property
    def state_root(self):
        return WORK

    def __init__(self, work=None, *, boundary=None):
        self.work = Path(work if work is not None else WORK / "supplies-v1").resolve()
        if not self.work.is_relative_to(self.state_root.resolve()):
            raise Blocked("Recovery state must remain isolated under increment-5.")
        self.boundary = boundary or (lambda phase, request_id: None)

    @staticmethod
    def permission(actor):
        if actor != "alice":
            raise Blocked("Denied: missing or unauthorized fictional profile.")

    @contextmanager
    def operation(self, actor, *, create=False, readonly=False):
        self.permission(actor)
        if os.name != "nt":
            raise Blocked("Checkpoint recovery is bounded to the current Windows platform.")
        if create:
            self.work.mkdir(parents=True, exist_ok=True)
        elif not (self.work / "state.sqlite3").exists():
            raise Blocked("No existing checkpoint task; no automatic creation/recovery.")
        with WriterLock(self.work):
            if not (self.work / "state.sqlite3").exists() and any(
                    p.name != ".writer.lock" for p in self.work.iterdir()):
                raise Blocked("Ambiguous orphaned state; no creation or replacement.")
            app = self.app_type(self.work, create=create, readonly=readonly)
            try:
                yield app
            finally:
                app.close()

    def task(self, app, actor, *, required=True):
        app.metadata()
        rows = app.db.execute("SELECT * FROM requests LIMIT 2").fetchall()
        totals = app.db.execute("SELECT * FROM totals_runs LIMIT 2").fetchall()
        checkpoints = app.db.execute("SELECT id FROM checkpoints LIMIT 2").fetchall()
        if not rows:
            if totals or checkpoints or any(self.work.glob("*.v1.csv")):
                raise Blocked("Ambiguous orphaned task; no replacement.")
            if required:
                raise Blocked("No prepared task/checkpoint to recover.")
            return None
        if len(rows) != 1 or len(totals) != 1 or len(checkpoints) > 1:
            raise Blocked("Ambiguous task/accounting; no recovery or replacement.")
        row, run = rows[0], totals[0]
        if (row["actor"] != actor or run["id"] != row["id"] or run["input_id"] != "supplies-v1"
                or run["calculations"] != 1 or row["dispatches"] != 0 or row["responses"] != 0
                or (checkpoints and checkpoints[0]["id"] != row["id"])):
            raise Blocked("Task identity/accounting mismatch; no recovery.")
        expected_artifact = app.artifact(row["id"]).name
        if any(path.name != expected_artifact for path in self.work.glob("*.v1.csv")):
            raise Blocked("Unexpected extra artifact; ambiguous single-task state.")
        return app.row(actor, row["id"])  # existing exact context + permission checks

    @staticmethod
    def valid_bytes(data):
        if (not isinstance(data, bytes) or not data or len(data) > MAX_BYTES or b"\0" in data
                or not data.endswith(b"\n")):
            raise Blocked("Invalid prepared artifact bytes.")
        try:
            rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))
        except (UnicodeError, csv.Error):
            raise Blocked("Invalid prepared CSV encoding/structure.") from None
        if (len(rows) != 5 or rows[0] != ["item", "quantity", "unit_price", "line_total"]
                or any(len(row) != 4 for row in rows) or rows[-1][:3] != ["TOTAL", "", ""]):
            raise Blocked("Invalid prepared CSV format; no calculation.")

    def checkpoint(self, app, actor, row):
        if (row["status"] not in ("prepared", "draft") or row["approval"] is not None
                or row["error"] is not None):
            raise Blocked("Task is not an unapproved prepared/draft checkpoint; no recovery.")
        cp = app.db.execute("SELECT id,substr(metadata,1,?) AS metadata, "
                            "substr(artifact,1,?) AS artifact,artifact_sha256,checkpoint_sha256 "
                            "FROM checkpoints WHERE id=?", (MAX_BYTES + 1, MAX_BYTES + 1, row["id"])).fetchone()
        if cp is None:
            raise Blocked("Missing checkpoint; no recomputation.")
        data = cp["artifact"]
        self.valid_bytes(data)
        if not isinstance(cp["metadata"], str) or len(cp["metadata"].encode("utf-8")) > MAX_BYTES:
            raise Blocked("Corrupt/oversized checkpoint metadata.")
        source = app.read(app.source)
        binding = app.binding(actor, source)
        if binding != json.loads(row["binding"]):
            raise Blocked("Checkpoint source/context changed; no recovery.")
        sha = digest(data)
        run = app.db.execute("SELECT generated_sha256 FROM totals_runs WHERE id=?", (row["id"],)).fetchone()
        expected = {"checkpoint_version": CHECKPOINT_VERSION, "id": row["id"],
                    "binding": binding, "artifact_sha256": sha, "bytes": len(data)}
        if (json.loads(cp["metadata"]) != expected or cp["artifact_sha256"] != sha
                or run[0] != sha or cp["checkpoint_sha256"] != digest(canonical(expected).encode("utf-8"))):
            raise Blocked("Corrupt checkpoint/context/hash; no recomputation.")
        return data

    @staticmethod
    def publish(app, request_id, data):
        # Exclusive creation is deliberate: partial/mismatched files NEVER replaced.
        with app.artifact(request_id).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())

    @staticmethod
    def finish(app, request_id):
        app.metadata()
        cursor = app.db.execute("UPDATE requests SET status='draft' WHERE id=? "
                                "AND status='prepared' AND approval IS NULL AND error IS NULL", (request_id,))
        if cursor.rowcount != 1:
            raise Blocked("Ambiguous completion state; no recovery.")
        app.db.commit()

    def prepare(self, app, actor):
        source = app.read(app.source)
        if digest(source) != csv_totals.INPUTS["supplies-v1"].sha256:
            raise Blocked("Registered source bytes changed; no calculation.")
        rows = csv_totals.validate(source)
        request_id = str(uuid.uuid4())
        binding = app.binding(actor, source)
        app.db.execute("INSERT INTO requests(id,actor,status,binding) VALUES(?,?,?,?)",
                       (request_id, actor, "computing", canonical(binding)))
        app.db.execute("INSERT INTO totals_runs VALUES(?,?,1,NULL)", (request_id, "supplies-v1"))
        app.db.commit()  # observable attempt BEFORE arithmetic, never retried
        try:
            data = csv_totals.calculate(rows)
            self.valid_bytes(data)
            sha = digest(data)
            metadata = {"checkpoint_version": CHECKPOINT_VERSION, "id": request_id,
                        "binding": binding, "artifact_sha256": sha, "bytes": len(data)}
            self.boundary("before_checkpoint", request_id)
            app.metadata()
            app.db.execute("INSERT INTO checkpoints VALUES(?,?,?,?,?)",
                           (request_id, canonical(metadata), sqlite3.Binary(data), sha,
                            digest(canonical(metadata).encode("utf-8"))))
            app.db.execute("UPDATE totals_runs SET generated_sha256=? WHERE id=?", (sha, request_id))
            app.db.execute("UPDATE requests SET status='prepared',usage='NOT_APPLICABLE' WHERE id=?", (request_id,))
            app.db.commit()
            self.boundary("checkpoint_persisted", request_id)
            self.publish(app, request_id, data)
            self.boundary("published", request_id)
            self.finish(app, request_id)
            return self.result(app, actor, request_id, "prepared_normally")
        except Exception:
            app.db.rollback()  # discard an incomplete checkpoint/completion transaction
            app.metadata()
            app.db.execute("UPDATE requests SET status='unresolved',error='Preparation/publication failed; no retry' WHERE id=?",
                           (request_id,))
            app.db.commit()
            raise Blocked("Preparation/publication unresolved; explicit review required, no retry.") from None

    def recover_task(self, app, actor, row):
        data = self.checkpoint(app, actor, row)
        path = app.artifact(row["id"])
        if path.exists():
            if app.read(path) != data:
                raise Blocked("Published output mismatch; no overwrite or recalculation.")
            action = "already_complete" if row["status"] == "draft" else "matched_published_output"
        else:
            if row["status"] == "draft":
                raise Blocked("Completed output missing; ambiguous state, no replacement.")
            self.publish(app, row["id"], data)
            action = "published_checkpoint_bytes"
        if row["status"] == "prepared":
            self.finish(app, row["id"])
        return self.result(app, actor, row["id"], action)

    @staticmethod
    def result(app, actor, request_id, action):
        return dict(app.status(actor, request_id), approved=False,
                    recovery_action=action,
                    artifact_sha256=app.details(actor, request_id)["generated_artifact_sha256"])

    def execute(self, actor, command, request_id=None, **approval):
        self.permission(actor)
        if command not in ("request", "recover", "review", "status", "approve", "repeat", "revoke"):
            raise Blocked("Unknown checkpoint operation.")
        try:
            with self.operation(actor, create=command == "request",
                                readonly=command in ("review", "status", "repeat")) as app:
                row = self.task(app, actor, required=command != "request")
                if request_id is not None and (row is None or request_id != row["id"]):
                    raise Blocked("Unknown checkpoint task ID.")
                if command == "request":
                    if row is None:
                        return self.prepare(app, actor)
                    if row["status"] == "approved":
                        return app.repeat(actor, row["id"])
                    raise Blocked("Existing task requires explicit recovery/review; no new calculation.")
                if command == "recover":
                    return self.recover_task(app, actor, row)
                if command == "approve":
                    return app.approve(actor, row["id"], **approval)
                return getattr(app, command)(actor, row["id"])
        except (ValueError, TypeError, KeyError, OSError, sqlite3.Error):
            raise Blocked("Invalid checkpoint/state or local I/O; no overwrite, retry or recomputation.") from None
