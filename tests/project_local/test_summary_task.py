"""I13 summary lifecycle tests with fake transport only; approvals SIMULATED."""

from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

from src.project_local.app import App, Blocked, SOURCE
from src.project_local import summary_task as t, summary_release as s
from test_summary_release import SummaryFixture, FakeExchange, FINAL, authorize


class SummaryTaskTests(SummaryFixture):
    def service(self):
        return t.SummaryService(self.paths, self.release)

    def draft(self):
        self.authorize()
        return self.service().run("alice", "request")[0]

    def approve(self):
        service = self.service()
        review, _ = service.run("alice", "review", s.TASK_ID)
        service.run("alice", "approve", s.TASK_ID,
                    source_sha=review["source_sha256"], artifact_sha=review["artifact_sha256"],
                    expires=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
                    confirmation="I reviewed and approve these exact bytes")
        return review

    def mutate(self, sql, *args):
        with closing(t.SummaryApp(self.paths)) as app:
            app.db.execute(sql, args); app.db.commit()

    def test_draft_separate_approval_reopen_exact_reuse_no_transport(self):
        result = self.draft()
        self.assertEqual((result["status"], result["approved"]), ("draft", False))
        with self.assertRaises(Blocked):
            self.service().run("alice", "request")
        review = self.approve()
        self.assertIn(FINAL, review["draft"])
        self.assertNotIn("PRIVATE FAKE THINKING", review["draft"])
        before = (self.paths.summary / "state.sqlite3").read_bytes()
        reopened = t.SummaryService(self.paths)  # No release/client even provided.
        self.assertEqual(reopened.saved("alice")[0]["status"], "approved")
        for command in ("request", "repeat"):
            result, status = reopened.run("alice", command, s.TASK_ID)
            self.assertEqual(result["artifact"], review["draft"])
            self.assertEqual(status["dispatches"], 1)
        self.assertEqual((self.paths.summary / "state.sqlite3").read_bytes(), before)
        self.assertEqual(len(self.fake.calls), 3)
        self.retain("approved-fake-reopen-reuse",
                    extra={"task_id":s.TASK_ID,"artifact_sha256":review["artifact_sha256"],
                           "same_bytes_after_reopen":True,"approval":"SIMULATED",
                           "state_db_unchanged_on_reuse":True})

    def test_denial_before_reads_release_or_store(self):
        with patch.object(App, "read", side_effect=AssertionError("Protected read")), \
             patch.object(t, "SummaryApp", side_effect=AssertionError("Store opened")):
            for command in ("request", "review", "repeat", "status", "approve", "revoke"):
                with self.assertRaisesRegex(Blocked, "Denied"):
                    self.service().run("bob", command, s.TASK_ID)
            with self.assertRaisesRegex(Blocked, "Denied"):
                self.service().saved("bob")
        self.assertFalse(self.fake.calls)
        self.assertFalse(self.paths.summary.exists())

    def test_unapproved_expired_revoked_tamper_context_inflight_block_without_replacement(self):
        self.draft()
        for status in ("draft", "in_flight", "unresolved", "revoked"):
            self.mutate("UPDATE requests SET status=?", status)
            with self.assertRaises(Blocked):
                self.service().run("alice", "request")
        self.mutate("UPDATE requests SET status='draft'")
        review = self.approve()
        with closing(t.SummaryApp(self.paths, readonly=True)) as app:
            approval = app.row("alice", s.TASK_ID)["approval"]
        expired = dict(json.loads(approval), expires="2000-01-01T00:00:00Z")
        self.mutate("UPDATE requests SET approval=?", json.dumps(expired))
        with self.assertRaisesRegex(Blocked, "expired"):
            self.service().run("alice", "request")
        self.mutate("UPDATE requests SET approval=?", approval)
        (self.paths.summary / (s.TASK_ID + ".v1.md")).write_bytes(b"tamper")
        with self.assertRaisesRegex(Blocked, "Artifact changed"):
            self.service().run("alice", "request")
        with patch.object(t, "SOURCE_SHA256", "0" * 64), self.assertRaisesRegex(Blocked, "context"):
            self.service().run("alice", "request")
        self.assertEqual(len(self.fake.calls), 3)

    def test_bad_final_or_timeout_retains_evidence_and_never_retries(self):
        # One scenario per isolated test scope; no quota reset or failed-result replacement.
        self.authorize()
        self.fake.response = {"model": s.MODEL, "done": True, "thinking": FINAL}
        with self.assertRaises(Blocked):
            self.service().run("alice", "request")
        capture = self.paths.summary / "response-evidence"
        self.assertTrue((capture / "response.bin").exists())
        self.assertTrue((capture / "fields.json").exists())
        with closing(t.SummaryApp(self.paths, readonly=True)) as app:
            row = app.row("alice", s.TASK_ID)
            self.assertEqual(row["status"], "unresolved")
            self.assertIn("FINAL_RESPONSE_MISSING", row["error"])
            self.assertIsNone(row["approval"])
        with self.assertRaises(Blocked):
            self.service().run("alice", "request")
        self.assertEqual(len(self.fake.calls), 3)

    def test_final_validation_and_pending_review_bytes(self):
        for value in (None, "", " \n", "x\0y", "x" * 65536):
            with self.subTest(value_type=type(value).__name__), self.assertRaises(Blocked):
                t.final_bytes(value, {}, {})
        self.draft()
        service = self.service()
        reviewed, _ = service.run("alice", "review", s.TASK_ID)
        self.paths.check(self.paths.summary / (s.TASK_ID + ".v1.md")).write_bytes(b"changed")
        with self.assertRaisesRegex(Blocked, "Reviewed hashes"):
            service.run("alice", "approve", s.TASK_ID, source_sha=reviewed["source_sha256"],
                        artifact_sha=reviewed["artifact_sha256"],
                        expires=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
                        confirmation="I reviewed and approve these exact bytes")

    def test_orphaned_store_requires_review_no_replacement(self):
        self.paths.summary.mkdir()
        (self.paths.summary / "orphan").write_text("SIMULATED orphan")
        with self.assertRaisesRegex(Blocked, "Incomplete"):
            self.service().run("alice", "request")
        self.assertFalse(self.fake.calls)

    def test_response_failure_matrix_and_timeout_are_retained(self):
        cases = [
            {"model": "wrong", "done": True, "response": FINAL},
            {"model": s.MODEL, "done": False, "response": FINAL},
            {"model": s.MODEL, "done": True, "error": "PRIVATE SERVER ERROR", "response": FINAL},
            {"model": s.MODEL, "done": True, "response": None},
            {"model": s.MODEL, "done": True, "response": ""},
            {"model": s.MODEL, "done": True, "response": "x\0y"},
            {"model": s.MODEL, "done": True, "response": "x" * 65536},
            {"model": s.MODEL, "done": True, "response": "\ud800"},
        ]
        for response in cases:
            with self.subTest(response_type=type(response.get("response")).__name__):
                with TemporaryDirectory(dir=self.paths.root) as root:
                    paths=s.Paths(Path(root));authorize(paths)
                    release=s.Release(paths,transport=FakeExchange(response))
                    service=t.SummaryService(paths,release)
                    with self.assertRaises(Blocked) as error:
                        service.run("alice","request")
                    self.assertNotIn("PRIVATE SERVER ERROR",str(error.exception))
                    with closing(t.SummaryApp(paths,readonly=True)) as app:
                        row=app.row("alice",s.TASK_ID)
                        self.assertEqual(row["status"],"unresolved")
                        self.assertIsNone(row["approval"])
                    self.assertFalse(list(paths.summary.glob("*.v1.md")))
                    before=dict(release.calls)
                    with self.assertRaises(Blocked):
                        service.run("alice","request")
                    self.assertEqual(release.calls,before)
        with TemporaryDirectory(dir=self.paths.root) as root:
            paths=s.Paths(Path(root));authorize(paths)
            release=s.Release(paths,transport=FakeExchange(error=TimeoutError("fake timeout")))
            with self.assertRaises(Blocked) as error:
                t.SummaryService(paths,release).run("alice","request")
            self.assertIn("TRANSPORT_TIMEOUT",str(error.exception))
            self.assertTrue((paths.summary/"response-evidence/response.bin").exists())
            self.assertFalse(list(paths.summary.glob("*.v1.md")))

    def test_crash_each_claim_blocks_reopen_without_dispatch_replacement(self):
        class Crash(BaseException): pass
        for phase in ("preflight-started","version-claimed","tags-claimed","generation-claimed","closed"):
            with self.subTest(phase=phase), TemporaryDirectory(dir=self.paths.root) as root:
                paths=s.Paths(Path(root));authorize(paths)
                release=s.Release(paths,transport=FakeExchange())
                reserve=release.reserve
                def crash(label,**data):
                    reserve(label,**data)
                    if label==phase:raise Crash()
                release.reserve=crash
                with self.assertRaises(Crash):
                    t.SummaryService(paths,release).run("alice","request")
                self.assertTrue(paths.claim(phase).exists())
                calls=dict(release.calls)
                with self.assertRaises(Blocked):
                    t.SummaryService(paths,release).run("alice","request")
                self.assertEqual(release.calls,calls)

    def test_capture_write_failure_leaves_consumed_fence_and_unapproved_unresolved(self):
        self.authorize()
        original = s.ollama.evidence_write
        def failed(path, data, limit, code):
            if path.name == "response.bin":
                raise s.ollama.CaptureError("SIMULATED capture failure", code="EVIDENCE_RAW_WRITE_FAILED")
            return original(path, data, limit, code)
        with patch.object(s.ollama, "evidence_write", failed), self.assertRaises(Blocked):
            self.service().run("alice", "request")
        self.assertTrue(self.paths.claim("generation-claimed").exists())
        with closing(t.SummaryApp(self.paths, readonly=True)) as app:
            row=app.row("alice",s.TASK_ID)
            self.assertEqual(row["status"],"unresolved")
            self.assertIsNone(row["approval"])
            self.assertIn("EVIDENCE_RAW_WRITE_FAILED",row["error"])
        self.assertFalse(list(self.paths.summary.glob("*.v1.md")))
        with self.assertRaises(Blocked):
            self.service().run("alice","request")
        self.assertEqual(self.release.calls["generation_post"],1)
