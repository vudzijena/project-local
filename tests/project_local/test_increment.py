"""Deterministic checks only; approvals below are simulated test actions."""

import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.project_local.app import App, Blocked, SOURCE, WORK, digest
from src.project_local.client import SubstituteClient
from src.project_local.__main__ import main


class CountingClient(SubstituteClient):
    def __init__(self):
        self.calls = 0

    def summarize(self, source):
        self.calls += 1
        return super().summarize(source)


class IncrementTests(unittest.TestCase):
    def setUp(self):
        WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="deterministic-", dir=WORK)
        self.folder = Path(self.temp.name)
        self.source = self.folder / "fixture.txt"
        self.source.write_bytes(SOURCE.read_bytes())
        self.now = datetime(2026, 10, 25, tzinfo=timezone.utc)
        self.client = CountingClient()
        self.app = self.open()

    def open(self):
        return App(self.folder / "state", self.source, self.client, lambda: self.now)

    def tearDown(self):
        self.app.close()
        self.temp.cleanup()

    def draft(self):
        return self.app.request("alice")["id"]

    def approved(self):
        request_id = self.draft()
        review = self.app.review("alice", request_id)
        self.app.approve("alice", request_id, review["source_sha256"],
                         review["artifact_sha256"], (self.now + timedelta(days=1)).isoformat(),
                         "I reviewed and approve these exact bytes")
        return request_id, review

    def test_denied_before_any_content_read_or_dispatch(self):
        for actor in (None, "", "bob", "unknown", "Alice"):
            with self.assertRaises(Blocked):
                self.app.request(actor)
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.client.calls, 0)
        self.assertEqual(self.app.db.execute("SELECT count(*) FROM requests").fetchone()[0], 0)

    def test_unknown_kind_and_disabled_client(self):
        with self.assertRaises(Blocked):
            self.app.request("alice", "csv")
        self.app.client = None
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.client.calls, 0)

    def test_draft_provenance_counts_and_no_automatic_approval(self):
        request_id = self.draft()
        review = self.app.review("alice", request_id)
        for fact in ("Maya", "400 units", "Leo", "20 October 2026", "undecided",
                     "unassigned", "22 October 2026", "source_sha256", "num_ctx",
                     "4096", "768", "substitute-local-model"):
            self.assertIn(fact, review["draft"])
        self.assertEqual(review["status"], "draft")
        status = self.app.status("alice", request_id)
        self.assertEqual((status["dispatches"], status["responses"]), (1, 1))
        self.assertEqual(status["usage"], "UNKNOWN")
        self.assertEqual(self.client.calls, 1)
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.client.calls, 1)

    def test_denied_all_protected_commands(self):
        request_id, _ = self.approved()
        self.app.reads.clear()
        for method in (self.app.review, self.app.repeat, self.app.status, self.app.revoke):
            with self.assertRaises(Blocked):
                method("bob", request_id)
        with self.assertRaises(Blocked):
            self.app.approve("bob", request_id, "", "", "", "")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.client.calls, 1)

    def test_approval_requires_confirmation_current_hashes_and_future_expiry(self):
        request_id = self.draft()
        review = self.app.review("alice", request_id)
        valid = ["alice", request_id, review["source_sha256"], review["artifact_sha256"],
                 (self.now + timedelta(days=1)).isoformat(),
                 "I reviewed and approve these exact bytes"]
        for index, value in ((2, "wrong"), (3, "wrong"), (4, "bad"),
                             (4, "2026-01-01T00:00:00Z"),
                             (4, "2027-01-01T00:00:00"), (5, "yes")):
            args = valid.copy()
            args[index] = value
            with self.assertRaises(Blocked):
                self.app.approve(*args)
        self.assertEqual(self.app.status("alice", request_id)["status"], "draft")

    def test_exact_approved_repeat_and_restart(self):
        request_id, review = self.approved()
        before = self.app.status("alice", request_id)
        self.app.close()
        self.app = self.open()
        result = self.app.request("alice")
        self.assertEqual(result["status"], "reused")
        self.assertEqual(result["artifact"].encode(), review["draft"].encode())
        self.assertEqual(self.app.status("alice", request_id), before)
        self.assertEqual(self.client.calls, 1)
        approval = json.loads(self.app.db.execute("SELECT approval FROM requests").fetchone()[0])
        for key in ("actor", "scope", "purpose", "source_sha256", "source_version",
                    "artifact_sha256", "artifact_version", "processor_version", "policy_version",
                    "approver", "approved_at", "expires"):
            self.assertIn(key, approval)

    def test_expired_no_reads_no_regeneration(self):
        request_id, _ = self.approved()
        self.now += timedelta(days=2)
        self.app.reads.clear()
        with self.assertRaises(Blocked):
            self.app.repeat("alice", request_id)
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.client.calls, 1)

    def test_revocation_blocks_repeat_and_regeneration(self):
        request_id, _ = self.approved()
        self.app.revoke("alice", request_id)
        self.app.reads.clear()
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.client.calls, 1)

    def test_source_change_blocks_before_artifact_read(self):
        request_id, _ = self.approved()
        self.source.write_text("changed fictional source", encoding="utf-8")
        self.app.reads.clear()
        with self.assertRaises(Blocked):
            self.app.repeat("alice", request_id)
        self.assertEqual(self.app.reads, [str(self.source)])
        self.assertEqual(self.client.calls, 1)

    def test_policy_processor_source_version_settings_invalidation(self):
        request_id, _ = self.approved()
        for name in ("POLICY", "PROCESSOR", "SOURCE_VERSION", "PURPOSE", "SETTINGS"):
            with patch("src.project_local.app." + name, "changed"):
                with self.assertRaises(Blocked):
                    self.app.repeat("alice", request_id)
        self.assertEqual(self.client.calls, 1)

    def test_tampered_artifact(self):
        request_id, _ = self.approved()
        self.app.artifact(request_id).write_text("changed draft", encoding="utf-8")
        with self.assertRaises(Blocked):
            self.app.repeat("alice", request_id)
        self.assertEqual(self.client.calls, 1)

    def test_source_change_before_approval(self):
        request_id = self.draft()
        self.source.write_text("changed", encoding="utf-8")
        review = self.app.review("alice", request_id)
        with self.assertRaises(Blocked):
            self.app.approve("alice", request_id, review["source_sha256"],
                             review["artifact_sha256"], "2027-01-01T00:00:00Z",
                             "I reviewed and approve these exact bytes")

    def test_client_error_preserved_no_retry(self):
        with patch.object(self.client, "summarize", side_effect=TimeoutError()):
            with self.assertRaises(Blocked):
                self.app.request("alice")
        row = self.app.db.execute("SELECT * FROM requests").fetchone()
        self.assertEqual((row["status"], row["dispatches"], row["responses"]),
                         ("unresolved", 1, 0))
        self.assertIn("TimeoutError", row["error"])
        with self.assertRaises(Blocked):
            self.app.request("alice")

    def test_invalid_response_preserved(self):
        with patch.object(self.client, "summarize", return_value={"text": ""}):
            with self.assertRaises(Blocked):
                self.app.request("alice")
        row = self.app.db.execute("SELECT * FROM requests").fetchone()
        self.assertEqual((row["status"], row["dispatches"], row["responses"]),
                         ("unresolved", 1, 1))

    def test_inflight_restart_unresolved_without_dispatch(self):
        request_id = self.draft()
        self.app.db.execute("UPDATE requests SET status='in_flight' WHERE id=?", (request_id,))
        self.app.db.commit()
        self.app.close()
        self.app = self.open()
        self.assertEqual(self.app.status("alice", request_id)["status"], "unresolved")
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.client.calls, 1)

    def test_oversized_source_no_dispatch(self):
        self.source.write_bytes(b"x" * 65537)
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.client.calls, 0)

    def test_cli_denial_does_not_open_state(self):
        with patch("src.project_local.__main__.App") as constructor:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--actor", "bob", "request"]), 2)
            constructor.assert_not_called()
        self.assertNotIn("Maya", output.getvalue())
        self.assertNotIn("alice-meeting", output.getvalue())

    def test_cli_full_substitute_flow(self):
        def run(args):
            # Each CLI invocation opens the same disposable test store.
            with patch("src.project_local.__main__.App", side_effect=lambda **kwargs: self.open()):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    code = main(["--actor", "alice", "--substitute"] + args)
            return code, json.loads(output.getvalue())

        code, draft = run(["request"])
        self.assertEqual(code, 0)
        request_id = draft["id"]
        _, review = run(["review", request_id])
        code, _ = run(["approve", request_id, "--source-sha256", review["source_sha256"],
                       "--artifact-sha256", review["artifact_sha256"],
                       "--expires", "2027-01-01T00:00:00Z", "--confirm",
                       "I reviewed and approve these exact bytes"])
        self.assertEqual(code, 0)
        _, reused = run(["request"])
        self.assertEqual(reused["artifact"], review["draft"])
        self.assertEqual(self.client.calls, 1)


if __name__ == "__main__":
    unittest.main()
