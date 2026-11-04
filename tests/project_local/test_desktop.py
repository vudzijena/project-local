"""I6 offline author checks; every approval here is SIMULATED in I6 fixtures."""

import contextlib
import json
import tempfile
import tkinter as tk
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.project_local import csv_totals, desktop_model as dm
from src.project_local.app import App, Blocked, digest
from src.project_local.desktop import DesktopWindow

EXPECTED = (b"item,quantity,unit_price,line_total\nnotebooks,3,4.50,13.50\n"
            b"pens,10,1.20,12.00\nfolders,2,3.00,6.00\nTOTAL,,,31.50\n")


class DesktopFixture(unittest.TestCase):
    def setUp(self):
        dm.WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="desktop-test-", dir=dm.WORK)
        self.work = Path(self.temp.name) / "state"
        self.backend = dm.DesktopBackend(self.work)
        self.model = dm.DesktopModel(self.backend)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.traps = [self.stack.enter_context(patch(name, side_effect=AssertionError("AI_FORBIDDEN")))
                      for name in ("src.project_local.ollama.OllamaClient", "src.project_local.client.SubstituteClient",
                                   "src.project_local.ollama.preflight", "src.project_local.ollama.exchange",
                                   "http.client.HTTPConnection", "socket.create_connection")]
        self.calc = self.stack.enter_context(patch.object(csv_totals, "calculate", wraps=csv_totals.calculate))

    def tearDown(self):
        for trap in self.traps: trap.assert_not_called()
        self.temp.cleanup()

    def future(self):
        return (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()

    def reviewed(self):
        rid = self.model.request()["id"]
        review = self.model.review()
        return rid, review

    def approved(self):
        rid, review = self.reviewed()
        self.model.approve(self.future(), True, dm.CONFIRMATION)
        return rid, review

    def mutate(self, sql, args=()):
        with contextlib.closing(dm.DesktopCsvApp(self.work)) as app:
            app.db.execute(sql, args);app.db.commit()


class DesktopTests(DesktopFixture):
    def test_construct_launch_model_has_no_io_or_processing(self):
        self.assertFalse(self.work.exists())
        self.assertIsNone(self.model.pending)
        self.calc.assert_not_called()
        self.assertEqual(self.model.load(), [])
        self.assertFalse(self.work.exists())

    def test_request_review_exact_bytes_hashes_provenance_unapproved(self):
        rid, review = self.reviewed()
        self.assertEqual(review["draft"].encode(), EXPECTED)
        self.assertEqual(review["artifact_sha256"], digest(EXPECTED))
        self.assertEqual(review["provenance"]["processing_route"], "ordinary-python-decimal")
        self.assertEqual(self.model.status["status"], "draft")
        self.assertIsNone(self.model.status["approved_artifact_sha256"])
        self.assertEqual(self.calc.call_count, 1)

    def test_approval_requires_current_review_checkbox_phrase(self):
        self.model.request()
        with self.assertRaises(Blocked):self.model.approve(self.future(),True,dm.CONFIRMATION)
        for checked, phrase in ((False,dm.CONFIRMATION),(True,"yes")):
            self.model.review()
            with self.assertRaises(Blocked):self.model.approve(self.future(),checked,phrase)
            self.assertIsNone(self.model.pending)
        self.assertEqual(self.backend.saved("alice")[0]["status"], "draft")

    def test_expiry_backend_checked_future_and_timezone(self):
        self.model.request()
        for expires in ("", "bad", "2000-01-01T00:00:00Z", "2099-01-01T00:00:00"):
            self.model.review()
            with self.assertRaises(Blocked):self.model.approve(expires,True,dm.CONFIRMATION)
        self.assertEqual(self.backend.saved("alice")[0]["status"], "draft")

    def test_selection_change_away_and_back_invalidates_review(self):
        rid, _ = self.reviewed()
        self.model.select("alice","other")
        self.model.select("alice",rid)
        self.assertIsNone(self.model.pending)
        with self.assertRaises(Blocked):self.model.approve(self.future(),True,dm.CONFIRMATION)
        self.model.review()
        self.model.select("bob",None);self.model.select("alice",rid)
        self.assertIsNone(self.model.pending)
        self.assertEqual(self.model.display,{})

    def test_changed_reviewed_file_blocks_approval_without_adopting_hash(self):
        rid, review = self.reviewed()
        (self.work/(rid+".v1.csv")).write_bytes(EXPECTED+b"tampered\n")
        with self.assertRaisesRegex(Blocked,"hashes do not match"):
            self.model.approve(self.future(),True,dm.CONFIRMATION)
        self.assertEqual(self.backend.saved("alice")[0]["status"],"draft")
        self.assertEqual(self.calc.call_count,1)

    def test_approved_reopen_repeat_identical_zero_work(self):
        rid, review = self.approved()
        before = (self.work/"state.sqlite3").read_bytes()
        reopened = dm.DesktopModel(dm.DesktopBackend(self.work))
        self.assertIsNone(reopened.selected)
        self.assertIsNone(reopened.status)
        self.assertEqual(self.calc.call_count,1)
        reopened.load()
        self.assertEqual(reopened.status["status"],"approved")
        result = reopened.repeat()
        self.assertEqual(result["artifact"].encode(),EXPECTED)
        self.assertEqual(digest(result["artifact"].encode()),review["artifact_sha256"])
        self.assertEqual(before,(self.work/"state.sqlite3").read_bytes())
        self.assertEqual(self.calc.call_count,1)

    def test_revoked_blocks_repeat_and_request_no_fallback(self):
        self.approved();self.model.revoke()
        for operation in (self.model.repeat,self.model.request):
            with self.assertRaises(Blocked):operation()
        self.assertEqual(self.calc.call_count,1)

    def test_expired_tampered_context_invalid_no_fallback(self):
        rid, _ = self.approved()
        with contextlib.closing(dm.DesktopCsvApp(self.work)) as app:
            approval=json.loads(app.row("alice",rid)["approval"])
            approval["expires"]="2000-01-01T00:00:00Z"
            app.db.execute("UPDATE requests SET approval=?",(json.dumps(approval),));app.db.commit()
        with self.assertRaises(Blocked):self.model.repeat()
        approval["expires"]=self.future()
        self.mutate("UPDATE requests SET approval=?",(json.dumps(approval),))
        with patch.object(csv_totals,"PROCESSOR","changed"):
            with self.assertRaises(Blocked):self.model.repeat()
        (self.work/(rid+".v1.csv")).write_bytes(EXPECTED+b"changed")
        with self.assertRaises(Blocked):self.model.repeat()
        self.assertEqual(self.calc.call_count,1)

    def test_denied_all_backend_actions_before_reads(self):
        rid, _ = self.approved()
        with patch.object(App,"read",side_effect=AssertionError("READ_FORBIDDEN")):
            for actor in (None,"","bob","unknown"):
                with self.assertRaises(Blocked):self.backend.saved(actor)
                for command in ("request","review","status","approve","repeat","revoke"):
                    with self.assertRaises(Blocked):self.backend.run(actor,command,rid)
        self.assertEqual(self.calc.call_count,1)

    def test_adapter_rejects_external_state_and_unsupported_route(self):
        with self.assertRaises(Blocked):dm.DesktopBackend(csv_totals.WORK)
        with self.assertRaises(Blocked):self.backend.run("alice","recover")
        self.assertFalse(self.work.exists())


class ActualWindowTests(DesktopFixture):
    """Mapped real Tk widgets; invoke() is AUTHOR automation, not human acceptance."""

    def setUp(self):
        super().setUp()
        self.root = tk.Tk()
        self.window = DesktopWindow(self.root,self.model,test_label="AUTHOR SIMULATED WINDOW TEST")
        self.root.update_idletasks();self.root.update()
        self.assertTrue(self.root.winfo_viewable())
        self.assertLessEqual(self.window.approve_button.winfo_rooty()+self.window.approve_button.winfo_height(),
                             self.root.winfo_rooty()+self.root.winfo_height())

    def tearDown(self):
        self.root.destroy()
        super().tearDown()

    def click(self,name):
        self.window.buttons[name].invoke();self.root.update()

    def ready(self):
        self.click("Request totals");self.click("Review selected")
        self.window.checkbox.invoke()
        self.window.phrase.set(dm.CONFIRMATION)
        self.window.expiry_button.invoke()
        self.root.update()

    def test_WINDOW_full_simulated_flow_selection_reset_reopen(self):
        self.assertFalse(self.work.exists())
        self.ready()
        rid=self.model.selected
        self.assertEqual(self.window.draft.get("1.0","end-1c").encode(),EXPECTED)
        self.assertIn("artifact_sha256",self.window.provenance.get("1.0","end-1c"))
        self.assertFalse(self.window.approve_button.instate(("disabled",)))
        self.window.actor.set("bob");self.root.update()
        self.assertFalse(self.window.checked.get())
        self.assertEqual(self.window.phrase.get(),"")
        self.assertIsNone(self.model.pending)
        self.assertEqual(self.window.source.get("1.0","end-1c"),"")
        self.click("Request totals")
        self.assertIn("Blocked",self.window.outcome.get())
        self.window.actor.set("alice");self.click("Load saved status");self.click("Review selected")
        self.window.checkbox.invoke();self.window.phrase.set(dm.CONFIRMATION);self.window.expiry_button.invoke()
        self.window.approve_button.invoke();self.root.update()
        self.assertEqual(self.model.status["status"],"approved")
        self.root.destroy()
        self.root=tk.Tk()
        self.model=dm.DesktopModel(dm.DesktopBackend(self.work))
        self.window=DesktopWindow(self.root,self.model,test_label="AUTHOR SIMULATED WINDOW TEST — REOPENED")
        self.root.update()
        self.assertIsNone(self.model.status)
        self.assertEqual(self.calc.call_count,1)
        self.click("Load saved status");self.assertEqual(self.model.status["status"],"approved")
        self.click("Repeat approved")
        self.assertEqual(self.window.draft.get("1.0","end-1c").encode(),EXPECTED)
        self.assertEqual(self.calc.call_count,1)
        self.click("Revoke");self.click("Repeat approved")
        self.assertIn("Blocked",self.window.outcome.get())
        self.assertEqual(self.calc.call_count,1)
        evidence={"observer":"author widget automation; all approvals SIMULATED","task_id":rid,
                  "mapped_real_window":True,"reopen_no_processing":True,"identical_bytes":True,
                  "selection_reset":True,"stored_calculations":1,"zero_ai_traps":True,"revoked_repeat_blocked":True}
        with (dm.WORK/("window-flow-"+rid+".json")).open("x",encoding="utf-8") as stream:json.dump(evidence,stream,indent=2)

    def test_WINDOW_bad_expiry_and_changed_review_bytes_block(self):
        self.ready()
        self.window.expiry.set("2000-01-01T00:00:00Z")
        self.window.approve_button.invoke();self.root.update()
        self.assertIn("Blocked",self.window.outcome.get())
        self.assertEqual(self.backend.saved("alice")[0]["status"],"draft")
        self.click("Review selected")
        self.window.checkbox.invoke();self.window.phrase.set(dm.CONFIRMATION);self.window.expiry_button.invoke()
        (self.work/(self.model.selected+".v1.csv")).write_bytes(EXPECTED+b"tamper")
        self.window.approve_button.invoke();self.root.update()
        self.assertIn("Blocked",self.window.outcome.get())
        self.assertIsNone(self.model.pending)
        self.assertFalse(self.window.checked.get())

    def test_WINDOW_task_selection_resets_confirmation_even_when_returned(self):
        self.ready()
        rid=self.model.selected
        self.window.task.set("other-task");self.root.update()
        self.window.task.set(rid);self.root.update()
        self.assertIsNone(self.model.pending)
        self.assertFalse(self.window.checked.get())
        self.assertEqual(self.window.phrase.get(),"")
        self.assertTrue(self.window.approve_button.instate(("disabled",)))

    def test_WINDOW_expired_context_tamper_block_without_fallback(self):
        self.ready();self.window.approve_button.invoke();self.root.update()
        rid=self.model.selected
        with contextlib.closing(dm.DesktopCsvApp(self.work)) as app:
            approval=json.loads(app.row("alice",rid)["approval"])
            approval["expires"]="2000-01-01T00:00:00Z"
            app.db.execute("UPDATE requests SET approval=?",(json.dumps(approval),));app.db.commit()
        self.click("Repeat approved")
        self.assertIn("expired",self.window.outcome.get())
        approval["expires"]=self.future();self.mutate("UPDATE requests SET approval=?",(json.dumps(approval),))
        with patch.object(csv_totals,"POLICY","changed"):
            self.click("Repeat approved")
        self.assertIn("Blocked",self.window.outcome.get())
        (self.work/(rid+".v1.csv")).write_bytes(EXPECTED+b"tampered")
        self.click("Repeat approved")
        self.assertIn("Blocked",self.window.outcome.get())
        self.assertEqual(self.window.draft.get("1.0","end-1c"),"")
        self.assertEqual(self.calc.call_count,1)


if __name__=="__main__":unittest.main()
