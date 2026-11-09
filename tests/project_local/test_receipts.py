"""I11 author tests. Every procedure/result approval is SIMULATED."""

from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
import unittest
from unittest.mock import patch

from src.project_local import csv_totals, receipts as r
from src.project_local.app import App, Blocked, digest
from src.project_local.desktop_model import CONFIRMATION
from src.project_local.procedure import CONFIRM_PROCEDURE
from src.project_local.receipt_desktop import ReceiptWindow


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        r.WORK.mkdir(parents=True, exist_ok=True)
        self.work = Path(self.enterContext(TemporaryDirectory(prefix="author-simulated-", dir=r.WORK))) / "state"
        self.backend = r.ReceiptBackend(self.work)
        self.model = r.ReceiptModel(self.backend)
        self.spy = self.enterContext(patch.object(csv_totals, "calculate", wraps=csv_totals.calculate))
        for name in ("src.project_local.ollama.OllamaClient", "src.project_local.client.SubstituteClient",
                     "src.project_local.ollama.preflight", "src.project_local.ollama.exchange",
                     "socket.create_connection", "http.client.HTTPConnection"):
            guard = self.enterContext(patch(name, side_effect=AssertionError("External/model forbidden")))
            self.addCleanup(guard.assert_not_called)

    def future(self):
        return (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

    def procedure(self):
        _, sha = self.backend.review_procedure("alice")
        self.backend.approve_procedure("alice", sha, self.future(), CONFIRM_PROCEDURE)

    def approve(self):
        review = self.model.review()
        self.model.approve(self.future(), True, CONFIRMATION)
        return review

    def db_approval(self):
        with closing(r.ReceiptApp(self.work, readonly=True)) as app:
            return app.row("alice", self.model.selected)["approval"]

    def test_calculation_and_separately_approved_identical_reuse_both_inputs(self):
        self.procedure()
        captures = []
        for input_id, total in (("supplies-v1", "31.50"), ("office-v1", "30.50")):
            self.model.select_input(input_id)
            result = self.model.request()
            receipt = self.backend.last_receipt.copy()
            self.assertEqual(result["status"], "draft")
            self.assertIsNone(self.db_approval())
            self.assertEqual(receipt["outcome"], "new calculation")
            self.assertEqual(receipt["action_calculations"], 1)
            self.assertEqual(receipt["input_id"], input_id)
            self.assertEqual(receipt["task_id"], result["id"])
            self.assertEqual(receipt["artifact_sha256"], result["artifact_sha256"])
            self.assertEqual(receipt["application_ai_calls"], "unknown")
            captures.append(receipt)
            with self.assertRaises(Blocked):
                self.model.repeat()
            self.assertEqual(self.backend.last_receipt["action_calculations"], 0)
            reviewed = self.approve()
            self.assertTrue(reviewed["draft"].endswith("TOTAL,,," + total + "\n"))
            before = (self.work / "state.sqlite3").read_bytes()
            for action in (self.model.request, self.model.repeat):
                reused = action()
                receipt = self.backend.last_receipt.copy()
                self.assertEqual(reused["artifact"].encode(), reviewed["draft"].encode())
                self.assertEqual(receipt["outcome"], "exact approved reuse")
                self.assertEqual(receipt["artifact_sha256"], digest(reused["artifact"].encode()))
                self.assertEqual(receipt["action_calculations"], 0)
                self.assertEqual(receipt["application_ai_calls"], "unknown")
                captures.append(receipt)
            self.assertEqual((self.work / "state.sqlite3").read_bytes(), before)
        self.assertEqual(self.spy.call_count, 2)
        path = r.WORK / ("receipts-" + self.model.selected + ".json")
        with path.open("x", encoding="utf8") as stream:
            json.dump({"observer": "author; approvals SIMULATED; spy counts are test instrumentation",
                       "test_calculator_calls": self.spy.call_count, "receipts": captures}, stream, indent=2)

    def test_permission_and_ineligible_receipts_redacted_no_replacement(self):
        with patch.object(App, "read", side_effect=AssertionError("Protected read")):
            self.model.actor = "bob"
            with self.assertRaisesRegex(Blocked, "Denied"):
                self.model.request()
        for key in ("input_id", "task_id", "artifact_sha256"):
            self.assertIsNone(self.backend.last_receipt[key])
        self.assertEqual(self.backend.last_receipt["action_calculations"], 0)
        self.model.actor = "alice"
        with self.assertRaisesRegex(Blocked, "Procedure not approved"):
            self.model.request()
        self.assertFalse(self.work.exists())
        self.procedure()
        self.model.request()
        self.approve()
        for case in ("expired", "revoked", "tampered", "context"):
            if case == "expired":
                with closing(r.ReceiptApp(self.work)) as app:
                    original = app.row("alice", self.model.selected)["approval"]
                    expired = dict(json.loads(original), expires="2000-01-01T00:00:00Z")
                    app.db.execute("UPDATE requests SET approval=?", (json.dumps(expired),)); app.db.commit()
            elif case == "revoked":
                self.model.revoke()
            elif case == "tampered":
                (self.work / (self.model.selected + ".v1.csv")).write_bytes(b"tamper")
            with self.subTest(case=case):
                with patch.object(csv_totals, "POLICY", "invalid" if case == "context" else csv_totals.POLICY):
                    with self.assertRaises(Blocked):
                        self.model.request()
                receipt = self.backend.last_receipt
                self.assertEqual(receipt["outcome"], "blocked")
                self.assertEqual(receipt["action_calculations"], 0)
                for key in ("input_id", "task_id", "artifact_sha256"):
                    self.assertIsNone(receipt[key])
            with closing(r.ReceiptApp(self.work)) as app:
                app.db.execute("UPDATE requests SET status='approved',approval=?", (original,)); app.db.commit()
        self.assertEqual(self.spy.call_count, 1)

    def test_timing_exact_backend_boundary_and_unknown_clock(self):
        self.backend.clock = iter((40.0, 40.25)).__next__
        with self.assertRaises(Blocked):
            self.model.request()
        self.assertEqual(self.backend.last_receipt["elapsed_seconds"], 0.25)
        self.assertIn("connection close", self.backend.last_receipt["timing_boundary"])
        self.backend.clock = iter((4.0, 3.0)).__next__
        with self.assertRaises(Blocked):
            self.model.request()
        self.assertEqual(self.backend.last_receipt["elapsed_seconds"], "unknown")
        self.spy.assert_not_called()

    def test_failed_new_attempt_count_is_observed_not_inferred_from_block_label(self):
        self.procedure()
        with patch.object(csv_totals, "calculate", side_effect=OSError("simulated calculation failure")):
            with self.assertRaises(Blocked):
                self.model.request()
        self.assertEqual(self.backend.last_receipt["outcome"], "blocked")
        self.assertEqual(self.backend.last_receipt["action_calculations"], 1)
        with self.assertRaises(Blocked):
            self.model.request()
        self.assertEqual(self.backend.last_receipt["action_calculations"], 0)

    def test_mapped_window_view_copy_redaction_and_no_lifecycle_effects(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        window = ReceiptWindow(root, self.model, test_label="AUTHOR SIMULATED I11 TEST")
        root.update()
        self.assertTrue(root.winfo_viewable())
        self.assertLessEqual(window.receipt_button.winfo_rooty() + window.receipt_button.winfo_height(),
                             root.winfo_rooty() + root.winfo_height())
        self.assertFalse(self.work.exists())
        self.procedure()
        window.buttons["Request totals"].invoke()
        self.assertIn("new calculation", window.receipt_text.get())
        self.approve()
        window.buttons["Repeat approved"].invoke()
        self.assertIn("exact approved reuse", window.receipt_text.get())
        before = {p.name: p.read_bytes() for p in self.work.iterdir() if p.is_file()}
        window.receipt_button.invoke()
        window.copy_receipt()
        self.assertEqual(json.loads(root.clipboard_get()), self.backend.last_receipt)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.work.iterdir() if p.is_file()})
        window.actor.set("bob"); root.update()
        self.assertEqual(window.receipt_body.get("1.0", "end-1c"), "No action receipt.")
        window.buttons["Request totals"].invoke()
        root.update()
        self.assertIn("blocked", window.receipt_text.get())
        window.copy_receipt()
        copied = json.loads(root.clipboard_get())
        self.assertIsNone(copied["task_id"])
        self.assertIsNone(copied["input_id"])
        self.assertIsNone(copied["artifact_sha256"])
        self.assertEqual(self.spy.call_count, 1)
