"""I6 thin CSV adapter/controller. Existing backend checks remain authoritative."""

from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path

from .app import App, Blocked, ROOT
from .csv_totals import CsvApp

WORK = ROOT / ".local/project-local/increment-6"
CONFIRMATION = "I reviewed and approve these exact bytes"


class DesktopCsvApp(CsvApp):
    @property
    def state_root(self):
        return WORK


class DesktopBackend:
    boundary = WORK
    app_type = DesktopCsvApp
    input_id = "supplies-v1"

    def __init__(self, work=None):
        self.work = Path(work if work is not None else self.boundary / "desktop").resolve()
        if not self.work.is_relative_to(self.boundary.resolve()):
            raise Blocked("Desktop state must remain under its assigned increment.")

    def permission(self, actor):
        App.permission(self, actor)  # same existing pure permission check, no store open

    def open_app(self, **options):
        return self.app_type(self.work, **options)

    @staticmethod
    def status(app, actor, request_id):
        result = app.status(actor, request_id)
        row = app.row(actor, request_id)
        approval = json.loads(row["approval"]) if row["approval"] else None
        return dict(result, approval_expires=approval["expires"] if approval else None)

    def saved(self, actor):
        self.permission(actor)
        if not (self.work / "state.sqlite3").exists():
            return []
        with closing(self.open_app(readonly=True)) as app:
            app.metadata()
            rows = app.db.execute("SELECT r.id FROM requests r JOIN totals_runs t ON t.id=r.id "
                                  "WHERE r.actor=? AND t.input_id=? ORDER BY r.rowid DESC", (actor, self.input_id)).fetchall()
            return [self.status(app, actor, row["id"]) for row in rows]

    def run(self, actor, command, request_id=None, **approval):
        self.permission(actor)
        if command not in ("request", "status", "review", "approve", "repeat", "revoke"):
            raise Blocked("Desktop supports only the registered CSV lifecycle.")
        if command != "request" and not request_id:
            raise Blocked("Select a saved task first.")
        readonly = command in ("review", "status", "repeat")
        with closing(self.open_app(create=command == "request", readonly=readonly)) as app:
            if command != "request":
                app.row(actor, request_id)
                if app.input_id != self.input_id:
                    raise Blocked("Task does not match the selected registered input.")
            if command == "request":
                result = app.request(actor, "csv-totals", self.input_id)
            elif command == "approve":
                result = app.approve(actor, request_id, **approval)
            else:
                result = getattr(app, command)(actor, request_id)
            return result, self.status(app, actor, result["id"])


@dataclass(frozen=True)
class ReviewedBytes:
    actor: str
    request_id: str
    source_sha256: str
    artifact_sha256: str


class DesktopModel:
    empty_message = "No saved I6 task. Request totals to create an unapproved draft."

    def __init__(self, backend=None):
        self.backend = backend if backend is not None else DesktopBackend()
        self.actor = "alice"
        self.selected = None
        self.tasks = []
        self.pending = None
        self.display = {}
        self.status = None
        self.outcome = "Ready — no action has run. Request totals or load saved status."

    def invalidate(self):
        self.pending = None
        self.display = {}

    def select(self, actor, request_id=None):
        if (actor, request_id) == (self.actor, self.selected):
            return False
        if actor != self.actor:
            self.tasks = []
        self.actor, self.selected = actor, request_id
        self.invalidate()
        self.status = None
        self.outcome = "Selection changed — review again before approval."
        return True

    def blocked(self, reason):
        self.invalidate()
        self.status = None
        self.outcome = "Blocked — " + reason

    def remember(self, status):
        self.status = status
        self.tasks = [status] + [item for item in self.tasks if item["id"] != status["id"]]

    def load(self):
        self.invalidate()
        tasks = self.backend.saved(self.actor)
        self.tasks = tasks
        if tasks:
            self.selected = tasks[0]["id"]
            self.status = tasks[0]
            self.outcome = "Saved status loaded — no processing or approval performed."
        else:
            self.selected, self.status = None, None
            self.outcome = self.empty_message
        return tasks

    def request(self):
        self.invalidate()
        result, status = self.backend.run(self.actor, "request")
        self.selected = result["id"]
        self.remember(status)
        if result["status"] == "reused":
            self.display = {"draft": result["artifact"], "provenance": status["provenance"],
                            "artifact_sha256": status["approved_artifact_sha256"],
                            "source_sha256": status["provenance"]["source_sha256"]}
            self.outcome = "Reused — identical approved bytes; no new calculation."
        else:
            self.outcome = "Calculated — new unapproved draft. Select Review before approval."
        return result

    def review(self):
        self.invalidate()
        result, status = self.backend.run(self.actor, "review", self.selected)
        self.remember(status)
        self.display = dict(result)
        self.pending = ReviewedBytes(self.actor, self.selected, result["source_sha256"], result["artifact_sha256"])
        self.outcome = "Reviewed bytes displayed — inspect source, CSV, provenance and hashes."
        return result

    def approve(self, expires, checked, phrase):
        self.backend.permission(self.actor)
        token = self.pending
        try:
            if token is None or (token.actor, token.request_id) != (self.actor, self.selected):
                raise Blocked("Review the current selection before approving.")
            if not checked or phrase != CONFIRMATION:
                raise Blocked("Deliberate review checkbox and exact confirmation phrase required.")
            # NEVER refresh/adopt new hashes here. Existing backend compares current bytes.
            result, status = self.backend.run(self.actor, "approve", self.selected,
                source_sha=token.source_sha256, artifact_sha=token.artifact_sha256,
                expires=expires, confirmation=phrase)
            self.remember(status)
            self.outcome = "Approved — exact reviewed hashes and supplied expiry recorded."
            return result
        finally:
            self.pending = None

    def repeat(self):
        self.invalidate()
        result, status = self.backend.run(self.actor, "repeat", self.selected)
        self.remember(status)
        self.display = {"draft": result["artifact"], "provenance": status["provenance"],
                        "artifact_sha256": status["approved_artifact_sha256"],
                        "source_sha256": status["provenance"]["source_sha256"]}
        self.outcome = "Reused — identical approved bytes; no new calculation."
        return result

    def revoke(self):
        self.invalidate()
        result, status = self.backend.run(self.actor, "revoke", self.selected)
        self.remember(status)
        self.outcome = "Revoked — later reuse will block without recalculation."
        return result
