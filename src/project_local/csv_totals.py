"""Registered fictional CSV arithmetic. No model client or general file import.

Reuses Increment 1 permission/review/explicit approval/exact-reuse methods, with
separate new state and task-specific context. Test approvals are simulated.
"""

import csv
import io
import json
import re
import time
import uuid
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
from typing import NamedTuple

from .app import App, Blocked, ROOT, MAX_BYTES, digest, utcnow

WORK = ROOT / ".local/project-local/increment-2"
PROCESSOR = "decimal-csv-totals-v1"
POLICY = "fictional-alice-csv-only-v1"


class RegisteredInput(NamedTuple):
    path: Path
    version: str
    sha256: str


INPUTS = {
    "supplies-v1": RegisteredInput(
        ROOT / "fixtures/synthetic/increment-2/supplies-v1.csv", "SYNTHETIC-SUPPLIES-V1",
        "0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c"),
    "malformed-v1": RegisteredInput(
        ROOT / "fixtures/synthetic/increment-2/malformed-v1.csv", "SYNTHETIC-MALFORMED-V1",
        "e505c67dd43238a394e42cd17c2e94b67505c02a9f97dc521edbcbfdf49efedb"),
}


def validate(data):
    """Validate every row before any line/grand-total calculation is dispatched."""
    if len(data) > MAX_BYTES:
        raise Blocked("CSV input exceeds size bound.")
    try:
        records = list(csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))
        if not records or records[0] != ["item", "quantity", "unit_price"]:
            raise Blocked("CSV requires exact item,quantity,unit_price header.")
        if not 1 <= len(records) - 1 <= 1000:
            raise Blocked("CSV requires 1 to 1000 data rows.")
        rows = []
        for record in records[1:]:
            if len(record) != 3:
                raise Blocked("CSV row must contain exactly three fields.")
            item, quantity_text, price_text = record
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 _-]{0,63}", item):
                raise Blocked("CSV item must be a safe nonempty identifier.")
            if any(not 1 <= len(value) <= 32 for value in (quantity_text, price_text)):
                raise Blocked("CSV numeric field exceeds bounds.")
            quantity, price = Decimal(quantity_text), Decimal(price_text)
            if not quantity.is_finite() or not price.is_finite():
                raise Blocked("CSV numeric values must be finite.")
            if quantity < 0 or quantity != quantity.to_integral_value() or price < 0:
                raise Blocked("CSV requires nonnegative integral quantities and nonnegative prices.")
            if not re.fullmatch(r"[0-9]+(?:\.0+)?", quantity_text):
                raise Blocked("CSV quantity must use plain integral decimal notation.")
            if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", price_text):
                raise Blocked("CSV price must use plain decimal notation with at most two fractional digits.")
            rows.append((item, quantity, price))
        return rows
    except (UnicodeError, csv.Error, InvalidOperation):
        raise Blocked("Invalid CSV encoding, structure or numeric value.") from None


def calculate(rows):
    """One observable ordinary-software calculation; no floating-point money."""
    deadline = time.monotonic() + 60
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("item", "quantity", "unit_price", "line_total"))
    # <=32-character numeric fields * <=1000 rows fit exactly in precision80.
    with localcontext() as context:
        context.prec = 80
        total = Decimal("0.00")
        for item, quantity, price in rows:
            if time.monotonic() > deadline:
                raise Blocked("CSV calculation deadline exceeded; no retry.")
            line_total = quantity * price
            total += line_total
            writer.writerow((item, str(int(quantity)), format(price, ".2f"), format(line_total, ".2f")))
        writer.writerow(("TOTAL", "", "", format(total, ".2f")))
    data = output.getvalue().encode("utf-8")
    if len(data) > MAX_BYTES:
        raise Blocked("CSV output exceeds size bound; no retry.")
    return data


class CsvApp(App):
    schema_version = 2

    @property
    def registered_inputs(self):
        return INPUTS

    def initialize_extra(self):
        """Optional tables in a fresh, separately versioned store."""

    def admit_new(self, actor):
        """Optional admission check after prior-result lookup."""

    def calculate_rows(self, rows):
        return calculate(rows)

    @property
    def state_root(self):
        # Default I2 boundary; the internal I3 subclass supplies its assigned root.
        return WORK

    def __init__(self, work=WORK, clock=utcnow, *, create=False, readonly=False):
        work = Path(work).resolve()
        if not work.is_relative_to(self.state_root.resolve()):
            raise Blocked("CSV state must remain under its assigned isolated state root.")
        self.input_id = "supplies-v1"
        fresh = not (work / "state.sqlite3").exists()
        if fresh and (not create or readonly):
            raise Blocked("Existing CSV state required; no implicit creation.")
        super().__init__(work, self.registered_inputs[self.input_id].path, clock=clock,
                         existing=not fresh, readonly=readonly)
        if fresh:
            # New I2 database only: no ALTER/migration of an existing schema.
            self.db.execute("""CREATE TABLE totals_runs (
                id TEXT PRIMARY KEY, input_id TEXT NOT NULL,
                calculations INTEGER NOT NULL, generated_sha256 TEXT)""")
            self.initialize_extra()
            self.db.execute(f"PRAGMA user_version={self.schema_version}")
            self.db.commit()
        elif self.db.execute("PRAGMA user_version").fetchone()[0] != self.schema_version:
            self.close()
            raise Blocked("CSV state schema mismatch; no migration.")

    @staticmethod
    def selection(kind, input_id):
        if kind != "csv-totals" or input_id not in INPUTS:
            raise Blocked("Unknown CSV request kind or registered input.")

    def binding(self, actor, source):
        registered = self.registered_inputs[self.input_id]
        return {"actor": actor, "scope": "alice-only", "purpose": "csv-totals-review",
                "task": "csv-totals", "input_id": self.input_id,
                "source_sha256": digest(source), "source_version": registered.version,
                "policy_version": POLICY, "processor_version": PROCESSOR,
                "artifact_version": 1, "format": "csv", "arithmetic": "Decimal",
                "processing_route": "ordinary-python-decimal"}

    def row(self, actor, request_id):
        row = super().row(actor, request_id)  # permission before metadata/content
        run = self.db.execute("SELECT * FROM totals_runs WHERE id=?", (request_id,)).fetchone()
        if run is None or run["input_id"] not in self.registered_inputs:
            raise Blocked("Unknown registered CSV processing context.")
        self.input_id = run["input_id"]
        self.source = self.registered_inputs[self.input_id].path
        expected = self.binding(actor, b"")
        expected["source_sha256"] = self.registered_inputs[self.input_id].sha256
        if json.loads(row["binding"]) != expected:
            raise Blocked("CSV processing context invalidated; no recalculation.")
        return row

    def artifact(self, request_id):
        return self.work / (str(uuid.UUID(request_id)) + ".v1.csv")

    def request(self, actor, kind="csv-totals", input_id="supplies-v1"):
        self.permission(actor)
        self.selection(kind, input_id)
        self.metadata()
        prior = self.db.execute(
            "SELECT r.id FROM requests r JOIN totals_runs t ON r.id=t.id "
            "WHERE r.actor=? AND t.input_id=? ORDER BY r.rowid DESC LIMIT 1",
            (actor, input_id)).fetchone()
        if prior is not None:
            return self.repeat(actor, prior["id"])  # no fallback calculation
        self.admit_new(actor)
        self.input_id = input_id
        self.source = self.registered_inputs[input_id].path
        source = self.read(self.source)
        if digest(source) != self.registered_inputs[input_id].sha256:
            raise Blocked("Registered CSV source bytes changed; no calculation.")
        rows = validate(source)
        request_id = str(uuid.uuid4())
        self.db.execute("INSERT INTO requests(id,actor,status,binding) VALUES(?,?,?,?)",
                        (request_id, actor, "in_flight", json.dumps(self.binding(actor, source), sort_keys=True)))
        self.db.execute("INSERT INTO totals_runs VALUES(?,?,1,NULL)", (request_id, input_id))
        self.db.commit()  # count attempt before arithmetic; never retry ambiguous work
        try:
            data = self.calculate_rows(rows)
            with self.artifact(request_id).open("xb") as stream:
                stream.write(data)
            self.metadata()
            self.db.execute("UPDATE totals_runs SET generated_sha256=? WHERE id=?", (digest(data), request_id))
            self.db.execute("UPDATE requests SET status='draft',usage='NOT_APPLICABLE' WHERE id=?", (request_id,))
            self.db.commit()
            return {"id": request_id, "status": "draft", "approved": False,
                    **self.details(actor, request_id), "artifact_sha256": digest(data)}
        except Exception as error:
            self.metadata()
            self.db.execute("UPDATE requests SET status='unresolved',error=? WHERE id=?",
                            ("CSV calculation/output unresolved: " + type(error).__name__ + "; no retry", request_id))
            self.db.commit()
            raise Blocked("CSV calculation/output unresolved; no retry.") from None

    def details(self, actor, request_id):
        row = self.row(actor, request_id)
        run = self.db.execute("SELECT * FROM totals_runs WHERE id=?", (request_id,)).fetchone()
        approval = json.loads(row["approval"]) if row["approval"] else None
        return {"task": "csv-totals", "input_id": run["input_id"],
                "provenance": json.loads(row["binding"]), "calculations": run["calculations"],
                "generated_artifact_sha256": run["generated_sha256"],
                "approved_artifact_sha256": approval.get("artifact_sha256") if approval else None,
                "dispatches": row["dispatches"], "responses": row["responses"]}

    def review(self, actor, request_id):
        result = super().review(actor, request_id)
        if result["source_sha256"] != self.registered_inputs[self.input_id].sha256:
            raise Blocked("Registered CSV source bytes changed; review blocked.")
        return dict(result, **self.details(actor, request_id))

    def status(self, actor, request_id):
        return dict(super().status(actor, request_id), **self.details(actor, request_id))
