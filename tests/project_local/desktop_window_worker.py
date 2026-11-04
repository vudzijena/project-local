"""Private visible author evidence. No owner approval; never used on default state."""

import atexit
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.project_local import app, csv_totals, client, ollama, desktop_model as dm

work = dm.WORK / "visual-author-test"
events = dm.WORK / "visual-author-events.jsonl"
counts = {key: 0 for key in ("OllamaClient", "SubstituteClient", "preflight", "exchange", "HTTPConnection", "create_connection")}
audit = {"calculations": 0, "protected_reads": 0, "ai_network_calls": counts, "pid": os.getpid()}


def trap(name):
    def forbidden(*args, **kwargs):
        counts[name] += 1
        raise app.Blocked("No AI/network in author window test")
    return forbidden


import http.client
import socket
ollama.OllamaClient = trap("OllamaClient")
client.SubstituteClient = trap("SubstituteClient")
ollama.preflight = trap("preflight")
ollama.exchange = trap("exchange")
http.client.HTTPConnection = trap("HTTPConnection")
socket.create_connection = trap("create_connection")
original_calculate, original_read = csv_totals.calculate, app.App.read


def calculate(rows):
    audit["calculations"] += 1
    return original_calculate(rows)


def read(self, path):
    audit["protected_reads"] += 1
    return original_read(self, path)


csv_totals.calculate, app.App.read = calculate, read
import tkinter as tk
from src.project_local.desktop import DesktopWindow
model = dm.DesktopModel(dm.DesktopBackend(work))
root = tk.Tk()
window = DesktopWindow(root, model, test_label="AUTHOR VISUAL TEST — SIMULATED approvals only")
original_perform = window.perform


def record(event):
    with events.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, sort_keys=True) + "\n")
        stream.flush()


def perform(operation):
    before = dict(calculations=audit["calculations"], protected_reads=audit["protected_reads"])
    result = original_perform(operation)
    record({"pid": os.getpid(), "event": "action", "action": operation.__name__, "actor": model.actor,
            "id": model.selected, "outcome": model.outcome, "saved_status": model.status,
            "calculation_calls": audit["calculations"] - before["calculations"],
            "protected_reads": audit["protected_reads"] - before["protected_reads"],
            "display_source": window.source.get("1.0", "end-1c"),
            "display_draft": window.draft.get("1.0", "end-1c"), "audit": audit})
    return result


window.perform = perform
root.update_idletasks();root.update()
record({"event": "launch", "pid": os.getpid(), "window_viewable": bool(root.winfo_viewable()),
        "work_exists": work.exists(), "audit": audit, "no_automatic_action": model.status is None})
print("AUTHOR_WINDOW_READY", os.getpid(), flush=True)


@atexit.register
def closing():
    record({"event": "closed", "pid": os.getpid(), "audit": audit})


root.mainloop()
