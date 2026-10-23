"""Disposable T1-only CLI. Standard library; no inference or general tool route."""
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "candidate-c" / "experiment-2026-10-23"
INPUT = RUN / "fixtures" / "t1-input.csv"
OUTPUT = RUN / "artifacts" / "t1-result.csv"
TRACE = RUN / "evidence" / "t1-attempt-1.json"


@dataclass(frozen=True)
class Request:
    request_id: str
    task_kind: str
    input_ref: str
    output_kind: str

    @classmethod
    def parse(cls, value):
        fields = {"request_id", "task_kind", "input_ref", "output_kind"}
        if type(value) is not dict or set(value) != fields:
            raise ValueError("Invalid request fields; actor authority is not accepted")
        if any(type(v) is not str or not v for v in value.values()):
            raise ValueError("Request fields must be nonempty strings")
        request = cls(**value)
        if (request.task_kind, request.input_ref, request.output_kind) != (
            "csv_totals", "T1-CSV-V1", "csv"
        ):
            raise ValueError("Unsupported task/input/output")
        return request


def process_csv(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
    if reader.fieldnames != ["item", "quantity", "unit_price"]:
        raise ValueError("Invalid CSV schema")
    rows = []
    total = Decimal("0.00")
    for row in reader:
        if set(row) != {"item", "quantity", "unit_price"} or not row["item"]:
            raise ValueError("Invalid CSV row")
        quantity, price = Decimal(row["quantity"]), Decimal(row["unit_price"])
        if not quantity.is_finite() or not price.is_finite():
            raise ValueError("Nonfinite input")
        if quantity < 0 or quantity != quantity.to_integral_value() or price < 0:
            raise ValueError("Invalid quantity/price")
        if price != price.quantize(Decimal("0.01")):
            raise ValueError("Price must have cent precision")
        line = quantity * price
        rows.append([row["item"], str(quantity), f"{price:.2f}", f"{line:.2f}"])
        total += line
    if not rows:
        raise ValueError("Empty input")
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["item", "quantity", "unit_price", "line_total"])
    writer.writerows(rows)
    writer.writerow(["TOTAL", "", "", f"{total:.2f}"])
    return output.getvalue().encode("utf-8")


def main():
    started = time.perf_counter()
    events = []
    trace = {
        "attempt": 1, "status": "failed", "events": events,
        "actor": "trusted-local-operator", "scope": "T1-CSV-V1 only",
        "processor_executions": 0, "model_calls": 0, "helper_calls": 0,
        "network_or_subprocess_attempts": [], "usage_known": True,
        "instrumentation_limit": "Python audit hook plus reviewed T1 source; not host-wide monitoring",
    }

    def guard(event, args):
        if event.startswith("socket.") or event.startswith("subprocess.") or event in {
            "os.system", "os.posix_spawn", "os.spawn", "ctypes.dlopen"
        }:
            trace["network_or_subprocess_attempts"].append(event)
            raise PermissionError("T1 forbids network/native loading/child processes")

    # Installed before intake; nothing in this module initializes a model/client.
    sys.addaudithook(guard)
    events.append("network_and_subprocess_guard_installed_before_intake")
    try:
        if len(sys.argv) != 2:
            raise ValueError("One JSON request argument required")
        request = Request.parse(json.loads(sys.argv[1]))
        trace["request"] = request.__dict__
        events.append("typed_intake_validated")
        # Authority is fixed by this operator-run fixture CLI, never request input.
        events.append("fixed_operator_scope_permission_checked")
        events.append("deterministic_csv_route_selected_no_model_or_helper")
        trace["reuse"] = "not implemented in T1-only prototype; no reuse claim"
        data = INPUT.read_bytes()
        trace["input_sha256"] = hashlib.sha256(data).hexdigest()
        events.append("permitted_fixture_read")
        trace["processor_executions"] += 1
        result = process_csv(data)
        events.append("decimal_csv_processor_completed")
        with OUTPUT.open("xb") as file:
            file.write(result)
        trace["output_sha256"] = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
        trace["output_ref"] = str(OUTPUT.relative_to(ROOT))
        events.append("editable_csv_written_and_read_back")
        trace["status"] = "completed"
    except Exception as exc:
        trace["error"] = {"type": type(exc).__name__, "message": str(exc)}
    finally:
        trace["elapsed_seconds"] = time.perf_counter() - started
        with TRACE.open("x", encoding="utf-8") as file:
            json.dump(trace, file, indent=2)
            file.write("\n")
    print(json.dumps(trace))
    return 0 if trace["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
