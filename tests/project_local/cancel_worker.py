"""Private I10 actual-console/worker fixture. Pauses are not production latency."""

import ctypes
import json
import os
from pathlib import Path
import signal
import sys
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.project_local import cancel_csv as c, csv_totals
from src.project_local.app import App, Blocked

mode = sys.argv[1]
if mode == "ctrl_c":
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.FreeConsole()  # detach the helper's own inherited console first
    assert kernel.AttachConsole(int(sys.argv[2])), ctypes.get_last_error()
    assert kernel.SetConsoleCtrlHandler(None, True)
    assert kernel.GenerateConsoleCtrlEvent(0, 0), ctypes.get_last_error()
    time.sleep(0.1)
    raise SystemExit(0)

work = Path(sys.argv[2]).resolve()
if not work.is_relative_to(c.WORK.resolve()):
    raise SystemExit("Private cancellation fixture must remain within I10.")
c.WORK = work.parent
phase = sys.argv[3]
events = work.parent / (work.name + "-events.jsonl")


def record(event, **values):
    with events.open("a", encoding="utf8") as stream:
        stream.write(json.dumps(dict(event=event, pid=os.getpid(), **values)) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


if mode == "worker":
    assert os.getppid() == int(sys.argv[4])
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    from src.project_local import ollama, client
    import socket
    import http.client

    def trap(*args, **kwargs):
        record("PROHIBITED_EXTERNAL")
        raise AssertionError("External/model prohibited")

    ollama.OllamaClient = ollama.preflight = ollama.exchange = client.SubstituteClient = trap
    socket.create_connection = http.client.HTTPConnection = trap
    original_calculate, original_publish = csv_totals.calculate, c.cp.Recovery.publish

    def calculate(rows):
        record("calculate")
        return original_calculate(rows)

    def publish(app, request_id, data):
        record("publish")
        return original_publish(app, request_id, data)

    def boundary(name, request_id):
        if name == phase:
            record("pause", phase=name)
            while True:
                time.sleep(0.1)

    with patch.object(csv_totals, "calculate", calculate), patch.object(c.cp.Recovery, "publish", staticmethod(publish)):
        c.ChildRecovery(work, boundary=boundary).execute("alice", "request")
    record("worker_completed")
elif mode == "supervisor":
    class TestController(c.Controller):
        def launch(self, command):
            return c.subprocess.Popen([sys.executable, "-B", __file__, "worker", str(work), phase, str(os.getpid())],
                                      stdout=c.subprocess.DEVNULL, stderr=c.subprocess.DEVNULL,
                                      creationflags=c.subprocess.CREATE_NO_WINDOW)

    controller = TestController("alice", work)
    print(json.dumps({"supervisor_pid": os.getpid(), "worker_pid": controller.start()}), flush=True)
    try:
        report = controller.wait()
        record("confirmed_parent", report=report)
        print(json.dumps(report), flush=True)
    finally:
        if controller.process.poll() is None:
            controller.process.terminate()
            controller.process.wait(timeout=5)
        controller._release()
