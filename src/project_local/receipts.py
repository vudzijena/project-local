"""I11 action receipts. Observations grant no approval or execution authority."""

from dataclasses import dataclass
import time
from pathlib import Path

from .app import Blocked, ROOT
from .csv_totals import CsvApp
from .procedure import ProcedureBackend, ProcedureCsvApp, ProcedureModel

WORK = ROOT / ".local/project-local/increment-11"
TIMING = "backend request/repeat entry to return/error after connection close; excludes UI and human review"


@dataclass
class ActionMeter:
    calculations: int = 0


class ReceiptApp(ProcedureCsvApp):
    @property
    def state_root(self):
        return WORK

    def __init__(self, work, *, meter=None, create=False, readonly=False):
        folder = Path(work).resolve()
        if not folder.is_relative_to(WORK.resolve()):
            raise Blocked("Receipt state must remain isolated under increment-11.")
        db = folder / "state.sqlite3"
        if db.is_symlink() or (not db.exists() and folder.exists() and any(folder.iterdir())):
            raise Blocked("Ambiguous receipt state; no replacement.")
        self.meter = meter
        # Same I7 schema/hooks, scoped to I11 without opening an accepted store.
        CsvApp.__init__(self, folder, create=create, readonly=readonly)

    def calculate_rows(self, rows):
        if self.meter is not None:
            self.meter.calculations += 1
        return super().calculate_rows(rows)


class ReceiptBackend(ProcedureBackend):
    boundary = WORK
    app_type = ReceiptApp

    def __init__(self, work=None, *, clock=time.monotonic):
        super().__init__(work)
        self.clock = clock
        self.active_meter = None
        self.last_receipt = None

    def open_app(self, **options):
        return self.app_type(self.work, meter=self.active_meter, **options)

    def run(self, actor, command, request_id=None, **approval):
        if command not in ("request", "repeat"):
            return super().run(actor, command, request_id, **approval)
        meter = ActionMeter()
        self.active_meter = meter
        started = self.clock()
        result = status = None
        try:
            result, status = super().run(actor, command, request_id, **approval)
            return result, status
        finally:
            finished = self.clock()
            self.active_meter = None
            ok = result is not None and status is not None
            reused = ok and result.get("status") == "reused"
            new = ok and result.get("status") == "draft"
            self.last_receipt = {
                "outcome": "exact approved reuse" if reused else "new calculation" if new else "blocked",
                "input_id": status["input_id"] if ok else None,
                "task_id": result["id"] if ok else None,
                "artifact_sha256": (status["approved_artifact_sha256"] if reused else
                                    result.get("artifact_sha256")) if ok else None,
                "action_calculations": meter.calculations,
                "calculation_measurement": "instance calculator invocation count, before dispatch; not stored cumulative counts",
                "application_ai_calls": "unknown",
                "ai_measurement": "no application AI invocation meter; author guards are separate evidence",
                "elapsed_seconds": finished - started if finished >= started else "unknown",
                "timing_boundary": TIMING,
                "explanation": ("Returned exact approved bytes; no replacement requested." if reused else
                                "Produced a new unapproved draft; separate exact-result approval required." if new else
                                "Action blocked; identities redacted; no automatic replacement attempted."),
                "authority": "No approval or execution authority. Procedure and exact-result approvals remain separate.",
            }


class ReceiptModel(ProcedureModel):
    def __init__(self, backend=None):
        super().__init__(backend if backend is not None else ReceiptBackend())

    def select(self, actor, request_id=None):
        changed = super().select(actor, request_id)
        if changed:
            self.backend.last_receipt = None
        return changed

    def select_input(self, input_id):
        previous = self.backend.input_id
        super().select_input(input_id)
        if input_id != previous:
            self.backend.last_receipt = None

    def load(self):
        self.backend.last_receipt = None
        return super().load()
