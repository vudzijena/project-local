"""One declared T3 sequence using the unchanged approved T2 intake/lookup."""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import sys
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "candidate-c" / "experiment-2026-10-23"
CODE = ROOT / "experiments" / "candidate-c" / "t2_reuse.py"
DB = RUN / "state" / "t2.sqlite3"


def main():
    request = (RUN / "fixtures" / "t2-request.json").read_text()
    original_open = Path.open
    with sqlite3.connect(DB) as con:
        original = json.loads(con.execute("SELECT metadata FROM fixture_state WHERE id=1").fetchone()[0])
    assert original["approval"]["state"] == "approved"
    assert hashlib.sha256(CODE.read_bytes()).hexdigest() == original["approval"]["binding"]["processor_sha256"]
    assert datetime.datetime.now(datetime.timezone.utc) < datetime.datetime.fromisoformat(original["approval"]["review_expires_at"])
    with (RUN / "evidence" / "t3-state-before.json").open("x") as file:
        json.dump(original, file, indent=2)
    spec = importlib.util.spec_from_file_location("c_approved_reuse", CODE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    observations = []
    current = None
    source_paths = {str(module.SOURCE.resolve()), str(module.ARTIFACT.resolve())}

    def audit(event, args):
        if current is not None and event == "open":
            try:
                path = str(Path(args[0]).resolve())
            except (TypeError, ValueError):
                return
            if path in source_paths:
                observations.append({"step": current, "event": "protected_file_open",
                                     "path": path, "mode": args[1]})

    def profile(frame, event, arg):
        if current is not None and event == "call" and frame.f_code.co_filename == str(CODE) and frame.f_code.co_name == "stage":
            observations.append({"step": current, "event": "route_stage",
                                 "stage": frame.f_locals["name"],
                                 "details": frame.f_locals["details"].copy()})

    sys.addaudithook(audit)
    steps = []
    for name in ("positive", "denied", "revoked"):
        state = json.loads(json.dumps(original))
        state["permissions"]["bob"] = {"read_source": False, "read_derivatives": False,
            "source_id": "ALICE-MEETING-V1", "purpose": "workshop-summary"}
        if name == "denied":
            state["operator_profile"]["actor"] = "bob"
        elif name == "revoked":
            state["permissions"]["alice"]["read_source"] = False
            state["permissions"]["alice"]["read_derivatives"] = False
            state["permission_revision"] = original["permission_revision"] + 1
        with sqlite3.connect(DB) as con:
            con.execute("UPDATE fixture_state SET metadata=? WHERE id=1", (json.dumps(state),))
        with (RUN / "evidence" / f"t3-{name}-state.json").open("x") as file:
            json.dump(state, file, indent=2)
        remap = {RUN / "evidence" / "t2-attempt-1.json": RUN / "evidence" / f"t3-{name}-trace.json",
                 RUN / "artifacts" / "t2-response.json": RUN / "artifacts" / f"t3-{name}-response.json"}

        def output_open(path, *args, **kwargs):
            return original_open(remap.get(path, path), *args, **kwargs)

        stdout = io.StringIO()
        started = time.perf_counter()
        current = name
        sys.setprofile(profile)
        try:
            with patch.object(Path, "open", output_open), patch.object(sys, "argv", [str(CODE), request]), contextlib.redirect_stdout(stdout):
                code = module.main()
        finally:
            sys.setprofile(None)
            current = None
        elapsed = time.perf_counter() - started
        with (RUN / "evidence" / f"t3-{name}-stdout.json").open("x") as file:
            file.write(stdout.getvalue())
        steps.append({"step": name, "exit_code": code, "wall_seconds": elapsed,
                      "actor": state["operator_profile"]["actor"],
                      "permission_revision": state["permission_revision"]})
    with (RUN / "evidence" / "t3-observed-events.json").open("x") as file:
        json.dump(observations, file, indent=2)
    with (RUN / "evidence" / "t3-sequence.json").open("x") as file:
        json.dump({"steps": steps, "normal_sequences": 1, "retries": 0,
                   "approved_code_sha256": hashlib.sha256(CODE.read_bytes()).hexdigest(),
                   "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   "adaptation": "Operator setup, evidence-output filename remapping and passive audit/profile observation; no eligibility/content/route replacement",
                   "final_state": "Alice permission revoked, revision 2; not restored"}, file, indent=2)
    print(json.dumps(steps))


if __name__ == "__main__":
    main()
