"""I13 fixed registry/CSV/summary integration; all approvals SIMULATED."""

from contextlib import closing
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from src.project_local.app import App, Blocked, SOURCE_VERSION
from src.project_local import integrated_model as m, summary_release as s, summary_task as t
from test_summary_release import SummaryFixture, FakeExchange


class IntegratedTests(SummaryFixture):
    def model(self):
        return m.IntegratedModel(m.IntegratedBackend(self.paths, release=self.release))

    def test_no_work_on_construct_selection_and_denial_before_reads(self):
        model = self.model()
        self.assertFalse(self.paths.summary.exists())
        self.assertFalse(self.paths.csv.exists())
        for task, input_id in ((m.CSV, "office-v1"), (m.MEETING, SOURCE_VERSION), (m.CSV, "supplies-v1")):
            model.select_task(task); model.select_input(input_id)
        self.assertFalse(self.fake.calls)
        self.assertFalse(self.paths.summary.exists())
        self.assertFalse(self.paths.csv.exists())
        with patch.object(App, "read", side_effect=AssertionError("Protected read")):
            for task in (m.CSV, m.MEETING):
                model.select_task(task);model.select("bob")
                with self.assertRaisesRegex(Blocked, "Denied"):
                    model.request()
                self.assertIsNone(model.backend.last_receipt["task_id"])
                if task == m.CSV:
                    self.assertEqual(model.backend.last_receipt["application_ai_calls"],"unknown")
        with self.assertRaises(Blocked):
            model.backend.choose("arbitrary", "source.txt")
        self.assertFalse(self.fake.calls)

    def test_csv_procedure_and_result_approvals_separate_no_summary_release(self):
        model = self.model()
        with self.assertRaises(Blocked):
            model.request()
        backend = model.backend
        _, manifest_hash = backend.review_procedure("alice")
        future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        backend.approve_procedure("alice", manifest_hash, future, "I reviewed and approve this procedure")
        for input_id, total in (("supplies-v1", "31.50"), ("office-v1", "30.50")):
            model.select_input(input_id)
            result = model.request()
            self.assertEqual(result["status"], "draft")
            with self.assertRaises(Blocked):
                model.repeat()
            review = model.review()
            self.assertTrue(review["draft"].endswith("TOTAL,,," + total + "\n"))
            model.approve(future, True, "I reviewed and approve these exact bytes")
            self.assertEqual(model.request()["artifact"], review["draft"])
            self.assertEqual(backend.last_receipt["action_calculations"], 0)
            self.assertEqual(backend.last_receipt["application_ai_calls"], "unknown")
        model.select_task(m.MEETING)
        with self.assertRaises(Blocked):
            model.request()
        with self.assertRaisesRegex(Blocked, "CSV procedure"):
            backend.review_procedure("alice")
        self.assertFalse(self.fake.calls)

    def test_summary_integrated_review_token_reuse_and_receipts(self):
        self.authorize()
        model = self.model()
        model.select_task(m.MEETING)
        result = model.request()
        self.assertEqual(result["status"], "draft")
        self.assertEqual(model.backend.last_receipt["application_ai_calls"], 1)
        review = model.review()
        model.select_task(m.CSV);model.select_task(m.MEETING)
        with self.assertRaisesRegex(Blocked, "Review the current"):
            model.approve((datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
                          True, "I reviewed and approve these exact bytes")
        model.load();model.review()
        model.approve((datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
                      True, "I reviewed and approve these exact bytes")
        self.assertEqual(model.repeat()["artifact"], review["draft"])
        self.assertEqual(model.backend.last_receipt["application_ai_calls"], 0)
        model.revoke()
        with self.assertRaises(Blocked):
            model.request()
        self.assertIsNone(model.backend.last_receipt["task_id"])
        self.assertEqual(len(self.fake.calls), 3)

    def test_no_old_state_or_legacy_request_bypass(self):
        self.authorize()
        with patch.object(App, "request", side_effect=AssertionError("Legacy request bypass")), \
             patch("src.project_local.ollama.release_selection", side_effect=AssertionError("Old release")):
            model = self.model(); model.select_task(m.MEETING)
            self.assertEqual(model.request()["status"], "draft")
        self.assertEqual(self.release.calls["generation_post"], 1)

    def test_default_production_release_is_disabled_and_state_remains_absent(self):
        model=m.IntegratedModel()
        model.select_task(m.MEETING)
        with patch.object(App,"read",side_effect=AssertionError("Protected source read")):
            with self.assertRaisesRegex(Blocked,"unreleased"):
                model.request()
        for path in (s.BASE/"csv",s.BASE/"meeting-summary-01",s.BASE/"releases"):
            self.assertFalse(path.exists())
        self.assertFalse(self.fake.calls)

    def test_unexpected_csv_owner_cannot_be_treated_as_no_prior_result(self):
        model=self.model()
        _,sha=model.backend.review_procedure("alice")
        model.backend.approve_procedure("alice",sha,
            (datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),
            "I reviewed and approve this procedure")
        model.request()
        with closing(model.backend.csv.app_type(self.paths.csv)) as app:
            app.db.execute("UPDATE requests SET actor='bob'");app.db.commit()
        with patch("src.project_local.csv_totals.calculate",side_effect=AssertionError("Replacement")):
            with self.assertRaisesRegex(Blocked,"ownership"):
                model.request()
