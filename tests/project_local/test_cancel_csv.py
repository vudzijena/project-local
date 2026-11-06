"""I10 author tests: actual Windows console Ctrl+C and directly owned workers."""

from contextlib import closing, redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp
import time
import unittest
from unittest.mock import patch

from src.project_local import cancel_csv as c, csv_totals
from src.project_local.app import App, Blocked

FIXTURE = Path(__file__).with_name("cancel_worker.py")
EXPECTED = (b"item,quantity,unit_price,line_total\nnotebooks,3,4.50,13.50\n"
            b"pens,10,1.20,12.00\nfolders,2,3.00,6.00\nTOTAL,,,31.50\n")


def snapshot(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}


@unittest.skipUnless(os.name == "nt", "Windows-only contract")
class CancelTests(unittest.TestCase):
    def setUp(self):
        self.base = c.WORK
        self.base.mkdir(parents=True, exist_ok=True)
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="unit-", dir=self.base))).resolve()
        self.enterContext(patch.object(c, "WORK", self.root))
        for name in ("src.project_local.ollama.OllamaClient", "src.project_local.ollama.preflight",
                     "src.project_local.ollama.exchange", "src.project_local.client.SubstituteClient",
                     "socket.create_connection", "http.client.HTTPConnection"):
            guard = self.enterContext(patch(name, side_effect=AssertionError("External/model forbidden")))
            self.addCleanup(guard.assert_not_called)

    def test_normal_owned_worker_and_completion_before_cancel(self):
        owner = c.Controller("alice", self.root / "normal")
        owner.start()
        owner.process.wait(timeout=10)
        report = owner.cancel()  # completion won before cancellation request
        self.assertTrue(report["worker_exit_confirmed"])
        self.assertEqual(report["exit_code"], 0)
        self.assertEqual(report["effect"], "publication_completed")
        state = snapshot(owner.work)
        self.assertEqual(next(data for name, data in state.items() if name.endswith(".v1.csv")), EXPECTED)
        self.assertEqual(owner.cancel(), report)
        self.assertEqual(snapshot(owner.work), state)
        self.assertIsNone(owner.lock)
        with closing(c.CancelApp(owner.work, readonly=True)) as app:
            row = app.db.execute("SELECT * FROM requests").fetchone()
            self.assertEqual(row["status"], "draft")
            self.assertIsNone(row["approval"])
            self.assertEqual((row["dispatches"], row["responses"]), (0, 0))

    def test_denied_before_launch_or_content_and_idle_cancel(self):
        with patch.object(App, "read", side_effect=AssertionError("Protected read")) as read, \
             patch.object(subprocess, "Popen", side_effect=AssertionError("Launch")) as launch:
            with self.assertRaisesRegex(Blocked, "Denied"):
                c.Controller("bob")
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(c.main(["--actor", "bob", "run"]), 1)
            idle = c.Controller("alice")
            self.assertEqual(idle.cancel(), {"status": "no_active_worker", "effects": "none"})
            self.assertEqual(idle.cancel(), idle.cancel())
            launch.assert_not_called()
            read.assert_not_called()
        self.assertFalse(idle.work.exists())

    def test_timeout_keeps_exclusion_and_does_not_claim_stopped(self):
        owner = c.Controller("alice", self.root / "timeout")
        owner.work.mkdir()
        owner.lock = c.cp.WriterLock(owner.work)
        owner.lock.__enter__()

        class StillRunning:
            pid = -1
            def poll(self): return None
            def terminate(self): pass
            def wait(self, timeout=None): raise subprocess.TimeoutExpired("simulated", timeout)

        owner.process = StillRunning()
        with patch.object(c, "effects", side_effect=AssertionError("Premature effects")):
            result = owner.cancel()
            self.assertFalse(result["worker_exit_confirmed"])
            self.assertEqual(result["status"], "cancellation_unconfirmed")
            with self.assertRaisesRegex(Blocked, "writer active"):
                with c.cp.WriterLock(owner.work): pass
            again = owner.cancel()
            self.assertFalse(again["worker_exit_confirmed"])
        owner._release()  # no actual child exists in this explicitly simulated timeout case

    def test_actual_ctrl_c_at_both_boundaries_and_publication_race(self):
        for phase, effect in (("before_checkpoint", "no_result_exists"),
                              ("checkpoint_persisted", "checkpoint_needs_explicit_recovery"),
                              ("published", "publication_completed")):
            with self.subTest(phase=phase):
                case = Path(mkdtemp(prefix="actual-console-", dir=self.base)).resolve()
                work = case / phase
                event_file = case / (phase + "-events.jsonl")
                startup = subprocess.STARTUPINFO()
                startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startup.wShowWindow = 0
                supervisor = subprocess.Popen(
                    [sys.executable, "-B", str(FIXTURE), "supervisor", str(work), phase],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=startup)
                try:
                    deadline = time.monotonic() + 15
                    while time.monotonic() < deadline:
                        events = [json.loads(line) for line in event_file.read_text().splitlines()] if event_file.exists() else []
                        if any(event["event"] == "pause" for event in events):
                            break
                        if supervisor.poll() is not None:
                            self.fail("Supervisor exited before pause: " + repr(supervisor.communicate()))
                        time.sleep(0.02)
                    else:
                        self.fail("Worker did not reach labelled boundary")
                    with patch.object(c, "WORK", case), \
                         patch.object(App, "read", side_effect=AssertionError("Contender read")):
                        for operation in ("request", "recover"):
                            with self.assertRaisesRegex(Blocked, "writer active"):
                                c.CancelRecovery(work).execute("alice", operation)
                    sent = subprocess.run([sys.executable, "-B", str(FIXTURE), "ctrl_c", str(supervisor.pid)],
                                          creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True, timeout=5)
                    self.assertEqual(sent.returncode, 0, sent.stderr.decode())
                    out, err = supervisor.communicate(timeout=10)
                    (case / "supervisor-stdout.jsonl").write_bytes(out)
                    (case / "supervisor-stderr.txt").write_bytes(err)
                    self.assertEqual(supervisor.returncode, 0, err.decode())
                    initial, report = [json.loads(line) for line in out.splitlines()]
                    self.assertEqual(report["worker_pid"], initial["worker_pid"])
                    self.assertTrue(report["cancellation_requested"])
                    self.assertTrue(report["worker_exit_confirmed"])
                    self.assertTrue(report["within_five_seconds"])
                    self.assertLessEqual(report["stop_seconds"], 5)
                    self.assertEqual(report["effect"], effect)
                    before = snapshot(work)
                    time.sleep(0.15)
                    self.assertEqual(snapshot(work), before)
                    events = [json.loads(line) for line in event_file.read_text().splitlines()]
                    self.assertEqual(sum(e["event"] == "calculate" for e in events), 1)
                    self.assertFalse(any(e["event"] == "PROHIBITED_EXTERNAL" for e in events))
                    self.assertEqual(sum(e["event"] == "publish" for e in events), int(phase == "published"))
                    with patch.object(c, "WORK", case):
                        with c.cp.WriterLock(work): pass  # exit confirmed and parent released
                        service = c.CancelRecovery(work)
                        with patch.object(csv_totals, "calculate", side_effect=AssertionError("Recovery recalculation")):
                            if phase == "before_checkpoint":
                                with self.assertRaises(Blocked):
                                    service.execute("alice", "recover")
                                self.assertEqual(snapshot(work), before)
                            else:
                                result = service.execute("alice", "recover")
                                self.assertEqual((work / (result["id"] + ".v1.csv")).read_bytes(), EXPECTED)
                                self.assertEqual((result["status"], result["approved"], result["calculations"]), ("draft", False, 1))
                                after = snapshot(work)
                                service.execute("alice", "recover")
                                self.assertEqual(snapshot(work), after)
                    print("ACTUAL WINDOWS CTRL+C", phase, json.dumps(report), flush=True)
                finally:
                    if supervisor.poll() is None:
                        cleanup = subprocess.run([sys.executable, "-B", str(FIXTURE), "ctrl_c", str(supervisor.pid)],
                                                 creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True, timeout=5)
                        (case / "cleanup-signal-stderr.txt").write_bytes(cleanup.stderr)
                        out, err = supervisor.communicate(timeout=10)
                        (case / "failure-supervisor-stdout.jsonl").write_bytes(out)
                        (case / "failure-supervisor-stderr.txt").write_bytes(err)
