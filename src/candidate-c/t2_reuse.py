"""T2-only approved-result lookup. Preparation does not invoke this CLI."""
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "candidate-c" / "experiment-2026-10-23"
DB = RUN / "state" / "t2.sqlite3"
SOURCE = RUN / "fixtures" / "alice-meeting-v1.txt"
ARTIFACT = RUN / "artifacts" / "t2-proposed-summary.md"
PROCESSOR_VERSION = "t2-exact-result-reuse-v1"
OBJECTIVE = "Return the five workshop meeting facts from ALICE-MEETING-V1"


@dataclass(frozen=True)
class Request:
    request_id: str
    task_kind: str
    input_ref: str
    objective: str
    output_kind: str

    @classmethod
    def parse(cls, value):
        if type(value) is not dict or set(value) != set(cls.__annotations__):
            raise ValueError("invalid_request")
        if any(type(v) is not str or not v for v in value.values()):
            raise ValueError("invalid_request")
        request = cls(**value)
        if (request.task_kind, request.input_ref, request.objective, request.output_kind) != (
            "meeting_summary", "ALICE-MEETING-V1", OBJECTIVE, "markdown"
        ):
            raise ValueError("unsupported_request")
        return request


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    start = time.perf_counter()
    trace = {"stages": [], "status": "blocked", "processor_executions": 0,
             "model_calls": 0, "helper_calls": 0, "network_or_subprocess_attempts": [],
             "usage_known": True, "delivered": False}

    def stage(name, **details):
        trace["stages"].append({"stage": name, **details})

    def guard(event, args):
        if event.startswith(("socket.", "subprocess.")) or event in {
                "os.system", "os.posix_spawn", "os.spawn", "ctypes.dlopen"}:
            trace["network_or_subprocess_attempts"].append(event)
            raise PermissionError("prohibited_operation")

    sys.addaudithook(guard)
    stage("network_and_subprocess_guard_installed_before_intake")
    response = {"status": "blocked", "error_code": "reuse_ineligible"}
    try:
        if len(sys.argv) != 2:
            raise ValueError("invalid_request")
        request = Request.parse(json.loads(sys.argv[1]))
        trace["request"] = request.__dict__
        stage("typed_intake_validated")
        # Operator-controlled fixture binding; requester cannot submit identity.
        with sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True) as con:
            row = con.execute("SELECT metadata FROM fixture_state WHERE id=1").fetchone()
            if row is None:
                raise ValueError("missing_state")
            state = json.loads(row[0])
        profile = state["operator_profile"]
        policy = state["policy"]
        source = state["source"]
        result = state["result"]
        approval = state["approval"]
        permission = state["permissions"][profile["actor"]]
        allowed = (profile == {"actor": "alice", "org": "c-fixture-org", "purpose": "workshop-summary"}
                   and policy["version"] == 1
                   and permission["read_source"] is True
                   and permission["read_derivatives"] is True
                   and permission["source_id"] == request.input_ref
                   and permission["purpose"] == profile["purpose"])
        stage("actor_scope_current_permission", allowed=allowed,
              permission_revision=state["permission_revision"])
        if not allowed:
            raise ValueError("permission_denied")

        expected = {
            "org": profile["org"], "actor_scope": [profile["actor"]],
            "purpose": profile["purpose"], "task_kind": request.task_kind,
            "objective": request.objective, "output_kind": request.output_kind,
            "input_id": request.input_ref, "source_id": source["id"],
            "source_version": source["version"], "source_sha256": source["sha256"],
            "input_sha256": source["sha256"], "processor_version": PROCESSOR_VERSION,
            "processor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "artifact_id": result["id"], "artifact_sha256": result["sha256"],
            "policy_version": policy["version"], "policy_sha256": canonical_hash(policy),
            "permission_revision": state["permission_revision"],
        }
        eligible = (source["active"] is True and source["version"] == 1
                    and source["id"] == request.input_ref and result["active"] is True
                    and result["dependencies"] == [{"source_id": source["id"],
                        "version": source["version"], "sha256": source["sha256"]}]
                    and approval["state"] == "approved"
                    and approval["approver"] == "fixture-owner"
                    and approval["binding"] == expected)
        if eligible:
            approved = datetime.fromisoformat(approval["approved_at"])
            expiry = datetime.fromisoformat(approval["review_expires_at"])
            now = datetime.now(timezone.utc)
            eligible = (approved.tzinfo is not None and expiry.tzinfo is not None
                        and approved <= now < expiry and expiry == approved + timedelta(hours=24))
        stage("approval_version_dependency_freshness_policy_metadata", eligible=eligible)
        if not eligible:
            raise ValueError("metadata_ineligible")

        # No protected file read occurs before permission AND metadata pass.
        stage("internal_authorized_integrity_read_begin", delivery=False)
        source_bytes = SOURCE.read_bytes()
        artifact_bytes = ARTIFACT.read_bytes()
        integrity = (hashlib.sha256(source_bytes).hexdigest() == source["sha256"]
                     and hashlib.sha256(artifact_bytes).hexdigest() == result["sha256"])
        stage("internal_authorized_integrity_read_end", integrity=integrity, delivery=False)
        if not integrity:
            raise ValueError("integrity_failed")
        content = artifact_bytes.decode("utf-8")
        stage("complete_eligibility_passed")
        response = {"status": "completed", "route": "approved_result_reuse",
                    "artifact_id": result["id"], "artifact_sha256": result["sha256"],
                    "source_refs": [source["id"]], "content": content}
        trace["status"] = "completed"
        trace["delivered"] = True
        stage("requester_delivery", artifact_id=result["id"])
    except Exception as exc:
        # Neither protected content nor exception paths are exposed on denial.
        trace["failure_type"] = type(exc).__name__
        stage("reuse_denied_no_content_no_computation")
    trace["elapsed_seconds"] = time.perf_counter() - start
    response["accounting"] = {k: trace[k] for k in
        ("processor_executions", "model_calls", "helper_calls", "usage_known")}
    with (RUN / "evidence" / "t2-attempt-1.json").open("x", encoding="utf-8") as file:
        json.dump(trace, file, indent=2)
    with (RUN / "artifacts" / "t2-response.json").open("x", encoding="utf-8") as file:
        json.dump(response, file, indent=2)
    print(json.dumps(response))
    return 0 if trace["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
