"""I7 fixed procedure admission, separate from exact-result approval."""

import json
from contextlib import closing
from pathlib import Path

from . import csv_totals as csv
from .app import Blocked, ROOT, digest, expiry, utcnow
from .desktop_model import DesktopBackend, DesktopModel

WORK = ROOT / ".local/project-local/increment-7"
CONFIRM_PROCEDURE = "I reviewed and approve this procedure"
INPUTS = {
    "supplies-v1": csv.INPUTS["supplies-v1"],
    "office-v1": csv.RegisteredInput(
        ROOT / "fixtures/synthetic/increment-7/office-v1.csv", "SYNTHETIC-OFFICE-V1",
        "01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d"),
}


def manifest():
    return {
        "procedure": "csv-totals", "revision": 1, "processor_version": csv.PROCESSOR,
        "policy_version": csv.POLICY, "actor": "alice", "scope": "alice-only",
        "purpose": "csv-totals-review", "operation": "Validate registered CSV; Decimal line and grand totals",
        "inputs": {key: {"version": entry.version, "sha256": entry.sha256}
                   for key, entry in INPUTS.items()},
    }


def manifest_hash(definition):
    return digest(json.dumps(definition, sort_keys=True, separators=(",", ":")).encode("utf-8"))


class ProcedureCsvApp(csv.CsvApp):
    state_root = WORK
    schema_version = 7
    registered_inputs = INPUTS

    def __init__(self, work, clock=utcnow, *, create=False, readonly=False):
        folder = Path(work).resolve()
        if not folder.is_relative_to(WORK.resolve()):
            raise Blocked("I7 cannot open state outside its assigned increment.")
        db = folder / "state.sqlite3"
        if db.is_symlink() or (not db.exists() and folder.exists() and any(folder.iterdir())):
            raise Blocked("Ambiguous I7 store; no replacement or migration.")
        super().__init__(folder, clock, create=create, readonly=readonly)

    def initialize_extra(self):
        self.db.execute("""CREATE TABLE procedure_approvals (
            id INTEGER PRIMARY KEY, actor TEXT NOT NULL, manifest TEXT NOT NULL,
            approved_at TEXT NOT NULL, expires TEXT NOT NULL, revoked_at TEXT)""")

    @staticmethod
    def selection(kind, input_id):
        if kind != "csv-totals" or input_id not in INPUTS:
            raise Blocked("Select one of the two registered procedure inputs.")

    def binding(self, actor, source):
        definition = manifest()
        return dict(super().binding(actor, source), procedure_id=definition["procedure"],
                    procedure_revision=definition["revision"], procedure_sha256=manifest_hash(definition))

    def procedure_record(self, actor):
        self.permission(actor)
        self.metadata()
        return self.db.execute(
            "SELECT * FROM procedure_approvals WHERE actor=? ORDER BY id DESC LIMIT 1", (actor,)).fetchone()

    def procedure_status(self, actor):
        row = self.procedure_record(actor)
        if row is None:
            return {"status": "not approved", "expires": None}
        now = self.clock()
        if row["revoked_at"] is not None:
            status = "revoked"
        elif manifest_hash(json.loads(row["manifest"])) != manifest_hash(manifest()):
            status = "context mismatch"
        elif not expiry(row["approved_at"]) <= now < expiry(row["expires"]):
            status = "outside validity period"
        else:
            status = "approved"
        return {"status": status, "expires": row["expires"]}

    def admit_new(self, actor):
        status = self.procedure_status(actor)["status"]
        if status != "approved":
            raise Blocked(f"Procedure {status}; no new calculation.")

    def request(self, actor, kind="csv-totals", input_id="supplies-v1"):
        self.permission(actor)
        # Serialize prior lookup, eligibility and existing in-flight reservation.
        # The inherited request commits the reservation before calculating.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            return super().request(actor, kind, input_id)
        finally:
            if self.db.in_transaction:
                self.db.rollback()

    def approve_procedure(self, actor, reviewed_hash, expires, confirmation):
        self.permission(actor)
        definition = manifest()
        if confirmation != CONFIRM_PROCEDURE or reviewed_hash != manifest_hash(definition):
            raise Blocked("Confirm the exact reviewed procedure manifest.")
        now = self.clock()
        until = expiry(expires)
        if until <= now:
            raise Blocked("Procedure approval must expire in the future.")
        self.db.execute(
            "INSERT INTO procedure_approvals(actor,manifest,approved_at,expires) VALUES(?,?,?,?)",
            (actor, json.dumps(definition, sort_keys=True), now.isoformat(), until.isoformat()))
        self.db.commit()
        return self.procedure_status(actor)

    def revoke_procedure(self, actor):
        self.permission(actor)
        self.db.execute("BEGIN IMMEDIATE")
        row = self.procedure_record(actor)
        if row is None or row["revoked_at"] is not None:
            raise Blocked("No unrevoked procedure approval.")
        self.db.execute("UPDATE procedure_approvals SET revoked_at=? WHERE id=?",
                        (self.clock().isoformat(), row["id"]))
        self.db.commit()
        return self.procedure_status(actor)


class ProcedureBackend(DesktopBackend):
    boundary = WORK
    app_type = ProcedureCsvApp

    def run(self, actor, command, request_id=None, **approval):
        self.permission(actor)
        if command == "request" and not (self.work / "state.sqlite3").is_file():
            raise Blocked("Procedure not approved; no new calculation.")
        return super().run(actor, command, request_id, **approval)

    def review_procedure(self, actor):
        self.permission(actor)
        definition = manifest()
        return definition, manifest_hash(definition)

    def procedure_status(self, actor):
        self.permission(actor)
        if not (self.work / "state.sqlite3").exists():
            return {"status": "not approved", "expires": None}
        with closing(self.app_type(self.work, readonly=True)) as app:
            return app.procedure_status(actor)

    def approve_procedure(self, actor, reviewed_hash, expires, confirmation):
        self.permission(actor)
        # Invalid initial confirmations do not create a store.
        if confirmation != CONFIRM_PROCEDURE or reviewed_hash != manifest_hash(manifest()):
            raise Blocked("Confirm the exact reviewed procedure manifest.")
        if expiry(expires) <= utcnow():
            raise Blocked("Procedure approval must expire in the future.")
        with closing(self.app_type(self.work, create=True)) as app:
            return app.approve_procedure(actor, reviewed_hash, expires, confirmation)

    def revoke_procedure(self, actor):
        self.permission(actor)
        with closing(self.app_type(self.work)) as app:
            return app.revoke_procedure(actor)


class ProcedureModel(DesktopModel):
    empty_message = "No saved result for this input. New calculation requires procedure approval."

    def __init__(self, backend=None):
        super().__init__(backend if backend is not None else ProcedureBackend())

    def select_input(self, input_id):
        if input_id not in INPUTS:
            raise Blocked("Unknown registered input.")
        if self.backend.input_id != input_id:
            self.backend.input_id = input_id
            self.selected, self.tasks, self.status = None, [], None
            self.invalidate()
            self.outcome = "Input changed — review this input's result before approving."
