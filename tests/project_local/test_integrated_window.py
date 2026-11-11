"""Actual mapped Tk plumbing with fake transport. All approvals SIMULATED."""

from datetime import datetime, timedelta, timezone
import json
import threading
import time
import tkinter as tk
from unittest.mock import patch

from src.project_local import integrated_model as m, summary_release as s
from src.project_local.integrated_desktop import IntegratedWindow
from test_summary_release import SummaryFixture


class IntegratedWindowTests(SummaryFixture):
    def window(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        model = m.IntegratedModel(m.IntegratedBackend(self.paths, release=self.release))
        window = IntegratedWindow(root, model, test_label="AUTHOR SIMULATED I13 WINDOW")
        root.update()
        self.assertTrue(root.winfo_viewable())
        self.assertIn("exact result bytes", window.checkbox.cget("text"))
        self.assertLessEqual(window.task_kind_box.winfo_rooty() + window.task_kind_box.winfo_height(),
                             root.winfo_rooty() + root.winfo_height())
        return root, model, window

    def finish(self, root, window):
        deadline = time.monotonic() + 5
        while window.busy and time.monotonic() < deadline:
            root.update()
            time.sleep(0.005)
        self.assertFalse(window.busy, "Fake worker did not finish")
        root.update()

    def test_window_startup_selection_unreleased_block_no_calls(self):
        root, model, window = self.window()
        window.task_kind.set(m.MEETING);root.update()
        self.assertTrue(window.procedure_button.instate(("disabled",)))
        self.assertFalse(self.paths.summary.exists())
        self.assertFalse(self.fake.calls)
        window.buttons["Request totals"].invoke()
        self.finish(root, window)
        self.assertIn("Blocked", window.outcome.get())
        self.assertIsNone(model.backend.last_receipt["task_id"])
        self.assertFalse(self.paths.summary.exists())
        self.assertFalse(self.fake.calls)

    def test_single_flight_main_thread_updates_explicit_review_and_reopen(self):
        self.authorize()
        root, model, window = self.window()
        window.task_kind.set(m.MEETING);root.update()
        entered, proceed = threading.Event(), threading.Event()
        original_transport = self.release.transport
        def held(method, route, payload=None, **kwargs):
            if route == "/api/generate":
                entered.set()
                if not proceed.wait(3):
                    raise TimeoutError("SIMULATED test wait")
            return original_transport(method, route, payload, **kwargs)
        self.release.transport = held
        render_threads = []
        original_render = window.render
        def render():
            render_threads.append(threading.get_ident())
            return original_render()
        window.render = render
        main_thread = threading.get_ident()
        window.buttons["Request totals"].invoke()
        try:
            self.assertTrue(entered.wait(2))
            self.assertTrue(window.busy)
            window.request_selected()  # Double request must have no second effect.
            self.assertTrue(window.profile_box.instate(("disabled",)))
            window.actor.set("bob")
            self.assertEqual(window.actor.get(), "alice")
            with patch("src.project_local.integrated_desktop.messagebox.showinfo") as warning:
                window.close_requested()
                warning.assert_called_once()
            self.assertTrue(root.winfo_exists())
        finally:
            proceed.set()
        self.finish(root, window)
        self.assertEqual(self.release.calls["generation_post"], 1)
        self.assertEqual(set(render_threads), {main_thread})
        self.assertEqual(model.status["status"], "draft")
        window.buttons["Review selected"].invoke()
        self.assertNotIn("PRIVATE FAKE THINKING", window.draft.get("1.0", "end-1c"))
        window.checkbox.invoke();window.phrase.set("I reviewed and approve these exact bytes")
        window.expiry.set((datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
        window.approve_button.invoke();root.update()
        self.assertEqual(model.status["status"], "approved")
        before = window.draft.get("1.0", "end-1c")
        window.buttons["Repeat approved"].invoke()
        self.assertEqual(window.draft.get("1.0", "end-1c"), before)
        self.assertEqual(self.release.calls["generation_post"], 1)
        window.actor.set("bob");window.buttons["Request totals"].invoke()
        self.finish(root, window)
        self.assertEqual(window.draft.get("1.0", "end-1c"), "")
        self.assertIsNone(model.backend.last_receipt["artifact_sha256"])

    def test_csv_mapped_selection_and_receipt_copy_stays_in_test_state(self):
        root,model,window=self.window()
        _,sha=model.backend.review_procedure("alice")
        model.backend.approve_procedure("alice",sha,
            (datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),
            "I reviewed and approve this procedure")
        for input_id,total in (("supplies-v1","31.50"),("office-v1","30.50")):
            window.input_var.set(input_id)
            window.buttons["Request totals"].invoke()
            window.buttons["Review selected"].invoke()
            self.assertIn("TOTAL,,,"+total,window.draft.get("1.0","end-1c"))
            self.assertEqual(model.status["status"],"draft")
            self.assertEqual(model.backend.last_receipt["application_ai_calls"],"unknown")
        self.assertFalse(self.fake.calls)
        window.task_kind.set(m.MEETING);root.update()
        self.assertEqual(window.source.get("1.0","end-1c"),"")
        self.assertFalse(self.paths.summary.exists())
