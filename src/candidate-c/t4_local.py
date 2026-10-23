"""Single bounded T4 local-summary route; no reusable approval or external route."""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "candidate-c" / "experiment-2026-10-23"
EXPECTED_HASH = "ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708"
DIGEST = "359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"


@dataclass(frozen=True)
class Request:
    request_id: str
    task_kind: str
    input_ref: str
    output_kind: str


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    started = time.perf_counter()
    trace_path = RUN / "evidence" / "t4-attempt-1.json"
    trace = {"status": "accepted", "events": [], "model_dispatches": 0,
             "model_responses": 0, "helper_calls": 0, "processor_executions": 0,
             "model_wait_seconds": 0, "network_events": [], "model_digest": DIGEST,
             "cold_warm": "no loaded models in pre-dispatch metadata; cold load expected"}

    def save():
        trace["elapsed_seconds"] = time.perf_counter() - started
        trace_path.write_text(json.dumps(trace, indent=2) + "\n", encoding="utf-8")

    def guard(event, args):
        if event == "socket.connect":
            trace["network_events"].append({"event": event, "destination": str(args[1])})
            if args[1] != ("127.0.0.1", 11434):
                raise PermissionError("Non-approved destination")
        if event.startswith("subprocess.") or event in {"os.system", "os.posix_spawn", "os.spawn"}:
            raise PermissionError("No child tools")

    sys.addaudithook(guard)
    trace["events"].append("loopback_only_guard_installed_before_intake")
    db = None
    try:
        if trace_path.exists():
            raise ValueError("Existing attempt evidence; no implicit retry")
        value = json.loads(sys.argv[1])
        if type(value) is not dict or set(value) != set(Request.__annotations__):
            raise ValueError("Invalid intake")
        if any(type(v) is not str or not v for v in value.values()):
            raise ValueError("Invalid request values")
        request = Request(**value)
        if (request.task_kind, request.input_ref, request.output_kind) != (
                "meeting_summary", "ALICE-MEETING-V1", "markdown"):
            raise ValueError("Unsupported request")
        trace["request"] = value
        trace["events"].append("typed_intake_validated")
        # Fresh T4 task state, trusted operator/public-fictional scope only.
        # Does not restore Alice's revoked T2/T3 permission or access its database.
        trace["actor"] = "trusted-local-operator"
        trace["scope"] = "reviewed fictional ALICE-MEETING-V1 only"
        trace["events"].append("fixed_operator_public_fixture_permission_checked")
        db_path = RUN / "state" / "t4.sqlite3"
        with db_path.open("xb"):
            pass
        db = sqlite3.connect(db_path)
        db.execute("CREATE TABLE task (id TEXT PRIMARY KEY, status TEXT NOT NULL)")
        db.execute("INSERT INTO task VALUES (?,?)", (request.request_id, "accepted"))
        db.commit()
        trace["events"].append("fresh_state_no_approved_result_local_generation_selected")
        source_path = RUN / "fixtures" / "alice-meeting-v1.txt"
        source_bytes = source_path.read_bytes()
        source_hash = hashlib.sha256(source_bytes).hexdigest()
        if source_hash != EXPECTED_HASH:
            raise ValueError("Fixture mismatch")
        trace["input_sha256"] = source_hash
        prompt = (
            "/no_think\nSummarize this fictional meeting in Markdown. State the workshop budget "
            "and approver, invitation owner and deadline, venue decision and booking owner, "
            "and next meeting date. Preserve unassigned/unknown ownership. Use only the source; "
            "do not invent facts. Return the concise final summary.\n\nSOURCE ALICE-MEETING-V1:\n"
            + source_bytes.decode("utf-8")
        )
        payload = {"model": "qwen3:4b", "prompt": prompt, "stream": False,
                   "options": {"num_ctx": 4096, "num_gpu": 0, "temperature": 0,
                               "num_predict": 768}, "keep_alive": "5m"}
        trace["settings"] = {k: v for k, v in payload.items() if k != "prompt"}
        with (RUN / "evidence" / "t4-generation-request.json").open("x", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
            data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        trace["processor_executions"] = 1
        trace["model_dispatches"] = 1
        trace["status"] = "running"
        trace["dispatch_utc"] = datetime.now(timezone.utc).isoformat()
        save()
        wait_started = time.perf_counter()
        try:
            with opener.open(req, timeout=1200) as response:
                raw = response.read()
        finally:
            trace["model_wait_seconds"] = time.perf_counter() - wait_started
        with (RUN / "evidence" / "t4-generation-response.json").open("xb") as f:
            f.write(raw)
        result = json.loads(raw)
        trace["model_responses"] = 1
        trace["model_metrics"] = {k: result.get(k) for k in ["model", "done", "done_reason",
            "total_duration", "load_duration", "prompt_eval_count", "prompt_eval_duration",
            "eval_count", "eval_duration"]}
        text = result.get("response")
        if type(text) is not str or not text.strip():
            raise ValueError("No final summary text; raw response preserved")
        artifact = text + "\n\n---\nSource: [ALICE-MEETING-V1](../fixtures/alice-meeting-v1.txt).\n" + (
            f"Source SHA-256: `{source_hash}`\n\n"
            f"Local model: qwen3:4b; digest `{DIGEST}`. Human review required.\n")
        output = RUN / "artifacts" / "t4-summary.md"
        with output.open("x", encoding="utf-8", newline="\n") as f:
            f.write(artifact)
        trace["output_sha256"] = hashlib.sha256(output.read_bytes()).hexdigest()
        trace["events"].append("model_text_preserved_editable_artifact_with_local_provenance_written")
        trace["status"] = "draft_pending_quality_check"
    except Exception as exc:
        trace["status"] = "failed"
        trace["error"] = {"type": type(exc).__name__, "message": str(exc)}
        trace["worker_cessation"] = "UNKNOWN on timeout/disconnection; no retry dispatched"
    finally:
        if db is not None:
            db.execute("UPDATE task SET status=?", (trace["status"],))
            db.commit()
            db.close()
        save()
    print(json.dumps(trace))
    return 0 if trace["status"] == "draft_pending_quality_check" else 1


if __name__ == "__main__":
    sys.exit(main())
