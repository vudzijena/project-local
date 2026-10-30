"""Owner-released one-attempt runner. Existing release intent permanently blocks rerun."""

import hashlib
import json
import sqlite3
import time
import uuid
import argparse
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .app import App, SOURCE, WORK, digest
from . import ollama

BASELINE = WORK / "walkthrough-a0292b52-89af-4221-a794-e0cfd7ef95e5"
BASELINE_ID = "99ea1166-de7b-48c3-980f-ec9c8c3560bf"


def baseline_identity():
    """No application startup on the preserved baseline: SQLite read-only."""
    with closing(sqlite3.connect((BASELINE / "state.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute("SELECT * FROM requests WHERE id=?", (BASELINE_ID,)).fetchone()
    return {"row_sha256": digest(json.dumps(row, sort_keys=True).encode()),
            "artifact_sha256": digest((BASELINE / (BASELINE_ID + ".v1.md")).read_bytes())}


def write_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)


def main(release_id=None):
    started = time.monotonic()
    selected, intent, fixed_work = ollama.release_selection(release_id)
    if intent.exists() or intent.is_symlink():
        raise SystemExit("STOP: release intent already exists; do not retry.")
    if fixed_work is not None and (fixed_work.exists() or fixed_work.is_symlink()):
        raise SystemExit("STOP: release state collision; do not replace.")
    baseline = baseline_identity()
    observations = ollama.preflight(release_id=selected)  # GET only; all gates before generation
    work = fixed_work if fixed_work is not None else WORK / ("live-release-" + str(uuid.uuid4()))
    work.mkdir(parents=True, exist_ok=False)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(__file__).parent.glob("*.py"))}
    write_json(work / "pre-dispatch.json", {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "preflight": observations, "source_sha256": digest(SOURCE.read_bytes()),
        "code_sha256": code, "baseline_identity": baseline,
        "release_id": selected, "intent_path": str(intent),
        "release": "one generation; no retry, no approval"})
    client = ollama.OllamaClient(observations, release_id=selected)
    failure = None
    request_started = time.monotonic()
    with closing(App(work=work, client=client)) as app:
        try:
            result = app.request("alice")
        except Exception as error:
            # No retry, repair or approval path exists in this runner.
            failure = type(error).__name__
            result = {"status": "unresolved", "failure": failure}
        rows = app.db.execute("SELECT id,status,approval,dispatches,responses,usage,waiting,error FROM requests").fetchall()
        statuses = [dict(row) for row in rows]
        draft = app.review("alice", result["id"]) if result.get("status") == "draft" else None
    report = {"release_id": selected, "work_directory": str(work), "result": result, "requests": statuses,
              "observed_response": client.last_response,
              "elapsed_seconds": time.monotonic() - started,
              "request_wall_seconds": time.monotonic() - request_started,
              "baseline_unchanged": baseline_identity() == baseline,
              "draft_review": draft,
              "worker_cessation": "UNKNOWN; not inferred from HTTP completion/disconnection"}
    write_json(work / "post-attempt.json", report)
    print(json.dumps(report, indent=2))
    return 2 if failure else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fixed owner-released one-attempt runner")
    parser.add_argument("--release", choices=(ollama.LEGACY_RELEASE_ID, ollama.DIAGNOSTIC_RELEASE_ID,
                                             ollama.TOKEN_DIAGNOSTIC_RELEASE_ID, ollama.QWEN25_RELEASE_ID), default=None)
    raise SystemExit(main(parser.parse_args().release))
