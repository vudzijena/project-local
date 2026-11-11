"""Fixed I13 task registry and permission-first CSV/summary coordination."""

import time
from itertools import islice

from .app import App, Blocked, SOURCE_VERSION
from .csv_totals import CsvApp
from .receipts import ReceiptApp, ReceiptBackend, ReceiptModel
from .summary_release import Paths, Release
from .summary_task import SummaryService

CSV = "csv-totals"
MEETING = "meeting-summary"
PAIRS = {(CSV, "supplies-v1"), (CSV, "office-v1"), (MEETING, SOURCE_VERSION)}


class ScopedCsvApp(ReceiptApp):
    @property
    def state_root(self):
        return self.paths.root

    def __init__(self, work, *, paths, meter=None, create=False, readonly=False):
        self.paths = paths
        if paths.check(paths.csv) != work:
            raise Blocked("Unassigned I13 CSV store.")
        db = paths.check(work / "state.sqlite3")
        if db.is_symlink() or (not db.exists() and work.exists() and any(work.iterdir())):
            raise Blocked("Ambiguous I13 CSV store; no replacement.")
        self.meter = meter
        CsvApp.__init__(self, work, create=create, readonly=readonly)

    def artifact(self, request_id):
        return self.paths.check(super().artifact(request_id))

    def request(self, actor, kind="csv-totals", input_id="supplies-v1"):
        self.permission(actor)
        self.selection(kind, input_id)
        self.metadata()
        rows = self.db.execute("SELECT id,actor FROM requests LIMIT 3").fetchall()
        runs = self.db.execute("SELECT id,input_id FROM totals_runs LIMIT 3").fetchall()
        if (len(rows) > 2 or len(runs) != len(rows) or
                {row["id"] for row in rows} != {run["id"] for run in runs} or
                any(row["actor"] != actor for row in rows) or
                any(run["input_id"] not in ("supplies-v1", "office-v1") for run in runs)):
            raise Blocked("Ambiguous I13 CSV ownership/accounting; no replacement.")
        for row in rows:
            self.row(actor, row["id"])
        artifacts = list(islice(self.work.glob("*.v1.csv"), 3))
        if len(artifacts) > 2 or any(path.name not in {self.artifact(row["id"]).name for row in rows}
                                     for path in artifacts):
            raise Blocked("Orphaned I13 CSV artifact; no replacement.")
        return super().request(actor, kind, input_id)


class ScopedCsvBackend(ReceiptBackend):
    @property
    def boundary(self):
        return self.paths.root

    def __init__(self, paths):
        self.paths = paths
        super().__init__(paths.csv)

    def app_type(self, work, **options):
        return ScopedCsvApp(work, paths=self.paths, **options)


class IntegratedBackend:
    def __init__(self, paths=None, *, release=None):
        self.paths = paths if paths is not None else Paths()
        self.csv = ScopedCsvBackend(self.paths)
        self.release = release
        if self.release is not None and self.release.paths != self.paths:
            raise Blocked("Summary release/store scope mismatch.")
        self.summary = SummaryService(self.paths, self.release)
        self.task = CSV
        self.input_id = "supplies-v1"
        self.last_receipt = None

    @staticmethod
    def permission(actor):
        App.permission(None, actor)

    def choose(self, task, input_id):
        if (task, input_id) not in PAIRS:
            raise Blocked("Choose an exact registered task/input pair.")
        self.task, self.input_id = task, input_id
        self.csv.input_id = input_id
        self.last_receipt = None

    def route(self, actor):
        self.permission(actor)
        if (self.task, self.input_id) not in PAIRS:
            raise Blocked("Unknown registered task/input.")
        return self.csv if self.task == CSV else self.summary

    def saved(self, actor):
        return self.route(actor).saved(actor)

    def run(self, actor, command, request_id=None, **approval):
        tracked = command in ("request", "repeat")
        start = time.monotonic()
        before = self.release.calls["generation_post"] if self.release is not None else None
        result = status = None
        if tracked and self.task == CSV:
            self.csv.last_receipt = None
        try:
            route = self.route(actor)
            result, status = route.run(actor, command, request_id, **approval)
            return result, status
        finally:
            if tracked:
                if self.task == CSV:
                    self.last_receipt = (dict(self.csv.last_receipt) if self.csv.last_receipt is not None else {
                        "outcome": "blocked", "input_id": None, "task_id": None, "artifact_sha256": None,
                        "action_calculations": "unknown", "application_ai_calls": "unknown",
                        "ai_measurement": "CSV invocation meter unavailable before route admission",
                        "elapsed_seconds": time.monotonic() - start,
                        "timing_boundary": "backend action; no CSV meter constructed",
                        "authority": "No approval or execution authority.",
                    })
                else:
                    ok = result is not None and status is not None
                    self.last_receipt = {
                        "outcome": "exact approved reuse" if ok and result["status"] == "reused"
                        else "new summary draft" if ok else "blocked",
                        "input_id": self.input_id if ok else None,
                        "task_id": result["id"] if ok else None,
                        "artifact_sha256": (status["approved_artifact_sha256"] if result["status"] == "reused"
                                            else result.get("artifact_sha256")) if ok else None,
                        "action_calculations": "unknown",
                        "application_ai_calls": (self.release.calls["generation_post"] - before
                                                 if before is not None else "unknown"),
                        "ai_measurement": "I13 application POST invocations, not completed model work or consumed fences",
                        "elapsed_seconds": time.monotonic() - start,
                        "timing_boundary": "backend action through connection close; excludes rendering/status refresh/human review",
                        "authority": "No approval. Procedure, live release and exact-result approval remain separate.",
                        "worker_cessation": "UNKNOWN",
                    }
                if result is None:
                    # Never reuse a previous authorized receipt on a permission/registry failure.
                    self.last_receipt = dict(self.last_receipt, outcome="blocked", input_id=None,
                                             task_id=None, artifact_sha256=None)

    def csv_only(self, actor):
        self.route(actor)
        if self.task != CSV:
            raise Blocked("CSV procedure approval cannot authorize a meeting summary.")

    def review_procedure(self, actor):
        self.csv_only(actor)
        return self.csv.review_procedure(actor)

    def approve_procedure(self, actor, *values):
        self.csv_only(actor)
        return self.csv.approve_procedure(actor, *values)

    def revoke_procedure(self, actor):
        self.csv_only(actor)
        return self.csv.revoke_procedure(actor)

    def procedure_status(self, actor):
        self.route(actor)
        if self.task == MEETING:
            return {"status": "not applicable; separate I13 live release required", "expires": None}
        return self.csv.procedure_status(actor)


class IntegratedModel(ReceiptModel):
    def __init__(self, backend=None):
        super().__init__(backend if backend is not None else IntegratedBackend())

    def clear_selection(self):
        self.selected, self.tasks, self.status = None, [], None
        self.invalidate()
        self.backend.last_receipt = None
        self.outcome = "Selection changed; no work performed. Review again before approval."

    def select_task(self, task):
        if task != self.backend.task:
            self.backend.choose(task, "supplies-v1" if task == CSV else SOURCE_VERSION)
            self.clear_selection()

    def select_input(self, input_id):
        if input_id != self.backend.input_id:
            self.backend.choose(self.backend.task, input_id)
            self.clear_selection()

    def request(self):
        result = super().request()
        if self.backend.task == MEETING and result["status"] == "draft":
            self.outcome = "New unapproved meeting draft; review all five fact groups and exact bytes."
        return result
