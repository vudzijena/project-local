"""I7 author checks: all procedure and result approvals are SIMULATED."""

from contextlib import ExitStack, closing
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from src.project_local import csv_totals, procedure as p, procedure_desktop as ui
from src.project_local.app import App, Blocked, digest
from src.project_local.desktop_model import CONFIRMATION

OFFICE = (b"item,quantity,unit_price,line_total\nlabels,4,2.25,9.00\n"
          b"clips,6,0.75,4.50\ntrays,2,8.50,17.00\nTOTAL,,,30.50\n")


class ProcedureTests(unittest.TestCase):
    def setUp(self):
        p.WORK.mkdir(parents=True, exist_ok=True)
        folder = tempfile.TemporaryDirectory(prefix="i7-simulated-", dir=p.WORK)
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name) / "state"
        self.backend = p.ProcedureBackend(self.work)
        self.model = p.ProcedureModel(self.backend)
        stack = self.enterContext(ExitStack())
        self.calculate = stack.enter_context(patch.object(csv_totals, "calculate", wraps=csv_totals.calculate))
        for target in ("src.project_local.ollama.OllamaClient", "src.project_local.client.SubstituteClient",
                       "src.project_local.ollama.exchange", "src.project_local.ollama.preflight",
                       "http.client.HTTPConnection", "socket.create_connection"):
            guard = stack.enter_context(patch(target, side_effect=AssertionError("External/model call forbidden")))
            self.addCleanup(guard.assert_not_called)

    def future(self):
        return (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()

    def approve_procedure(self):
        _, reviewed_hash = self.backend.review_procedure("alice")
        return self.backend.approve_procedure("alice", reviewed_hash, self.future(), p.CONFIRM_PROCEDURE)

    def approve_result(self):
        review = self.model.review()
        self.model.approve(self.future(), True, CONFIRMATION)
        return review

    def mutate(self, sql, *args):
        with closing(p.ProcedureCsvApp(self.work)) as app:
            app.db.execute(sql, args)
            app.db.commit()

    def test_permission_before_store_or_content_and_no_procedure(self):
        self.model.select_input("office-v1")
        with patch.object(App, "read", side_effect=AssertionError("Unexpected protected read")) as read:
            with patch.object(p.ProcedureCsvApp, "__init__", side_effect=AssertionError("Unexpected DB open")):
                with self.assertRaisesRegex(Blocked, "Procedure not approved"):
                    self.model.request()
                for operation, args in (
                    (self.backend.run, ("request",)), (self.backend.run, ("review", "fake")),
                    (self.backend.run, ("repeat", "fake")), (self.backend.run, ("status", "fake")),
                    (self.backend.run, ("approve", "fake")), (self.backend.run, ("revoke", "fake")),
                    (self.backend.saved, ()), (self.backend.review_procedure, ()),
                    (self.backend.procedure_status, ()), (self.backend.revoke_procedure, ()),
                    (self.backend.approve_procedure, ("fake", self.future(), p.CONFIRM_PROCEDURE)),
                ):
                    with self.subTest(operation=operation, args=args), self.assertRaisesRegex(Blocked, "Denied"):
                        operation("bob", *args)
            read.assert_not_called()
        self.assertFalse(self.work.exists())
        self.calculate.assert_not_called()

    def test_procedure_confirmation_digest_and_future_expiry_required(self):
        _, reviewed_hash = self.backend.review_procedure("alice")
        for hashed, expires, phrase in (
            ("bad", self.future(), p.CONFIRM_PROCEDURE),
            (reviewed_hash, self.future(), CONFIRMATION),
            (reviewed_hash, "2000-01-01T00:00:00Z", p.CONFIRM_PROCEDURE),
            (reviewed_hash, "2039-01-01T00:00:00", p.CONFIRM_PROCEDURE),
        ):
            with self.assertRaises(Blocked):
                self.backend.approve_procedure("alice", hashed, expires, phrase)
        with patch.object(csv_totals, "POLICY", "changed"), self.assertRaises(Blocked):
            self.backend.approve_procedure("alice", reviewed_hash, self.future(), p.CONFIRM_PROCEDURE)
        self.assertFalse(self.work.exists())
        self.calculate.assert_not_called()

    def test_first_approval_does_not_transfer_and_exact_second_reuse(self):
        self.assertEqual(self.approve_procedure()["status"], "approved")
        first = self.model.request()
        self.assertTrue(self.approve_result()["draft"].endswith("TOTAL,,,31.50\n"))
        self.model.select_input("office-v1")
        second = self.model.request()
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual((second["status"], second["approved"], second["calculations"]), ("draft", False, 1))
        self.assertEqual((second["dispatches"], second["responses"]), (0, 0))
        self.assertEqual(second["artifact_sha256"], digest(OFFICE))
        self.assertIsNone(self.model.status["approved_artifact_sha256"])
        self.assertEqual(second["provenance"]["input_id"], "office-v1")
        self.assertEqual(second["provenance"]["source_sha256"], p.INPUTS["office-v1"].sha256)
        self.assertEqual(second["provenance"]["procedure_sha256"], p.manifest_hash(p.manifest()))
        self.assertEqual(second["provenance"]["procedure_revision"], 1)
        for repeat in (self.model.request, self.model.repeat):
            with self.assertRaisesRegex(Blocked, "explicit review/approval"):
                repeat()
        self.assertEqual(self.calculate.call_count, 2)
        self.assertEqual(self.approve_result()["draft"].encode(), OFFICE)
        before = (self.work / "state.sqlite3").read_bytes()
        reopened = p.ProcedureModel(p.ProcedureBackend(self.work))
        reopened.select_input("office-v1")
        self.assertEqual(reopened.load()[0]["status"], "approved")
        self.assertEqual(reopened.request()["artifact"].encode(), OFFICE)
        self.assertEqual(reopened.repeat()["artifact"].encode(), OFFICE)
        self.assertEqual(self.calculate.call_count, 2)
        self.assertEqual((self.work / "state.sqlite3").read_bytes(), before)

    def test_revoked_expired_mismatched_procedure_preserves_result_approval(self):
        self.approve_procedure()
        first = self.model.request()["id"]
        self.approve_result()
        with closing(p.ProcedureCsvApp(self.work, readonly=True)) as app:
            approval = app.row("alice", first)["approval"]
        for state in ("outside validity period", "context mismatch", "revoked"):
            self.approve_procedure()
            if state == "revoked":
                self.backend.revoke_procedure("alice")
            elif state == "context mismatch":
                self.mutate("UPDATE procedure_approvals SET manifest=? WHERE id=(SELECT MAX(id) FROM procedure_approvals)",
                            json.dumps(dict(p.manifest(), revision=99)))
            else:
                self.mutate("UPDATE procedure_approvals SET expires=? WHERE id=(SELECT MAX(id) FROM procedure_approvals)",
                            "2000-01-01T00:00:00Z")
            self.assertEqual(self.backend.procedure_status("alice")["status"], state)
            with patch.object(App, "read", side_effect=AssertionError("Premature source read")):
                self.model.select_input("office-v1")
                with self.assertRaisesRegex(Blocked, state):
                    self.model.request()
            self.model.select_input("supplies-v1")
            with patch.object(p.ProcedureCsvApp, "procedure_status", side_effect=AssertionError("Result reuse first")):
                self.assertEqual(self.model.request()["status"], "reused")
            with closing(p.ProcedureCsvApp(self.work, readonly=True)) as app:
                self.assertEqual(app.row("alice", first)["approval"], approval)
        with patch.object(csv_totals, "POLICY", "changed"), self.assertRaisesRegex(Blocked, "context invalidated"):
            self.model.request()
        expired_result = dict(json.loads(approval), expires="2000-01-01T00:00:00Z")
        self.mutate("UPDATE requests SET approval=? WHERE id=?", json.dumps(expired_result), first)
        with self.assertRaisesRegex(Blocked, "Approval expired"):
            self.model.request()
        self.mutate("UPDATE requests SET approval=? WHERE id=?", approval, first)
        (self.work / (first + ".v1.csv")).write_bytes(b"altered")
        with self.assertRaisesRegex(Blocked, "Artifact changed"):
            self.model.request()
        self.assertEqual(self.calculate.call_count, 1)

    def test_input_switch_invalidates_pending_and_legacy_store_is_rejected(self):
        self.approve_procedure()
        self.model.request()
        self.model.review()
        self.model.select_input("office-v1")
        self.model.select_input("supplies-v1")
        self.assertFalse(self.model.display)
        with self.assertRaisesRegex(Blocked, "Review the current selection"):
            self.model.approve(self.future(), True, CONFIRMATION)
        legacy = self.work.parent / "legacy-copy"
        with patch.object(csv_totals, "WORK", self.work.parent), closing(csv_totals.CsvApp(legacy, create=True)):
            pass
        before = (legacy / "state.sqlite3").read_bytes()
        with self.assertRaisesRegex(Blocked, "schema mismatch"):
            p.ProcedureBackend(legacy).approve_procedure("alice", p.manifest_hash(p.manifest()),
                                                        self.future(), p.CONFIRM_PROCEDURE)
        self.assertEqual((legacy / "state.sqlite3").read_bytes(), before)

    def test_mapped_window_distinguishes_procedure_draft_approval_reuse_and_block(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        window = ui.ProcedureWindow(root, self.model, test_label="AUTHOR SIMULATED I7 TEST")
        root.update()
        self.assertTrue(root.winfo_viewable())
        self.assertLessEqual(window.procedure_button.winfo_rooty() + window.procedure_button.winfo_height(),
                             root.winfo_rooty() + root.winfo_height())
        self.assertFalse(self.work.exists())
        window.input_var.set("office-v1")
        window.buttons["Request totals"].invoke()
        self.assertIn("Blocked", window.outcome.get())
        future = self.future()

        class SimulatedDialog(ui.ProcedureDialog):
            def body(self, frame):
                focus = super().body(frame)

                def simulate():
                    self.expires.insert(0, future)
                    self.phrase.insert(0, p.CONFIRM_PROCEDURE)
                    self.approve_button.invoke()
                    if not self.result:
                        self.cancel()

                self.bind("<Map>", lambda event: self.after_idle(simulate) if event.widget is self else None)
                return focus

        with patch.object(ui, "ProcedureDialog", SimulatedDialog):
            window.procedure_button.invoke()
        self.assertIn("Procedure: approved", window.procedure_text.get())
        window.buttons["Request totals"].invoke()
        self.assertIn("draft", window.saved_status.get())
        window.buttons["Review selected"].invoke()
        self.assertEqual(window.draft.get("1.0", "end-1c").encode(), OFFICE)
        window.checkbox.invoke()
        window.confirm_entry.insert(0, CONFIRMATION)
        window.expiry_entry.insert(0, future)
        window.approve_button.invoke()
        self.assertIn("approved", window.saved_status.get())
        window.buttons["Repeat approved"].invoke()
        self.assertIn("Reused", window.outcome.get())
        self.assertEqual(window.draft.get("1.0", "end-1c").encode(), OFFICE)
        self.assertEqual(self.calculate.call_count, 1)
