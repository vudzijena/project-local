"""Private I5 fault fixture: real process, real CLI, isolated state and call guards."""

import atexit
import contextlib
import json
import os
import sqlite3
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.project_local import checkpoint as cp, csv_totals, app, client, ollama

work = Path(sys.argv[1]).resolve()
command = sys.argv[2]
phase = sys.argv[3] if len(sys.argv) > 3 else "none"
actor = sys.argv[4] if len(sys.argv) > 4 else "alice"
if not work.is_relative_to(cp.WORK.resolve()):
    raise SystemExit("Worker fixture must remain under I5")
events = work.parent / "process-events.jsonl"
audit = {"pid": os.getpid(), "calculations": 0, "publications": 0, "protected_reads": 0, "store_openings": 0,
         "ai_network_calls": {key: 0 for key in ("preflight", "OllamaClient", "SubstituteClient",
                                                "exchange", "HTTPConnection", "create_connection")}}


def record(event, **values):
    with events.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(dict(event=event, pid=os.getpid(), **values), sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def trap(name):
    def forbidden(*args, **kwargs):
        audit["ai_network_calls"][name] += 1
        record("prohibited_ai_network", name=name)
        raise app.Blocked("No AI/network in I5 fixture")
    return forbidden


import http.client
import socket
ollama.preflight = trap("preflight")
ollama.OllamaClient = trap("OllamaClient")
client.SubstituteClient = trap("SubstituteClient")
ollama.exchange = trap("exchange")
http.client.HTTPConnection = trap("HTTPConnection")
socket.create_connection = trap("create_connection")
original_calculate, original_read = csv_totals.calculate, app.App.read
original_init = cp.CheckpointApp.__init__
original_publish = cp.Recovery.publish


def calculate(rows):
    audit["calculations"] += 1
    record("calculate")
    if command != "request":
        raise app.Blocked("Recovery recalculation forbidden")
    return original_calculate(rows)


def read(self, path):
    audit["protected_reads"] += 1
    return original_read(self, path)


def initialize(self, *args, **kwargs):
    audit["store_openings"] += 1
    return original_init(self, *args, **kwargs)


def publish(app_instance, request_id, data):
    audit["publications"] += 1
    record("publish")
    return original_publish(app_instance, request_id, data)


csv_totals.calculate, app.App.read = calculate, read
cp.CheckpointApp.__init__ = initialize
cp.Recovery.publish = staticmethod(publish)
record("guards_installed", entries=list(audit["ai_network_calls"]))


def boundary(name, request_id):
    if name != phase:
        return
    with contextlib.closing(sqlite3.connect((work / "state.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
        data = db.execute("SELECT artifact FROM checkpoints WHERE id=?", (request_id,)).fetchone()[0]
    marker = {"phase": name, "id": request_id, "pid": os.getpid(), "artifact_sha256": app.digest(data)}
    record("paused", **{k: v for k, v in marker.items() if k != "pid"})
    print(json.dumps(marker), flush=True)
    # Parent must kill and observe exit; timeout is a failing safety bound, not a retry.
    if not threading.Event().wait(45):
        raise TimeoutError("Parent did not interrupt isolated child within bound")


@atexit.register
def save_audit():
    with (work.parent / ("audit-" + str(os.getpid()) + ".json")).open("x", encoding="utf-8") as stream:
        json.dump(audit, stream, sort_keys=True)


original_recovery = cp.Recovery
cp.Recovery = lambda: original_recovery(work, boundary=boundary)
from src.project_local.__main__ import main
raise SystemExit(main(["--actor", actor, "--checkpoint-csv", command]))
