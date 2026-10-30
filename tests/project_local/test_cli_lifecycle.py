"""CLI lifecycle on synthetic SQLite only, with hard model/network traps."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from pathlib import Path

from src.project_local import ollama
from src.project_local.app import App, SOURCE, WORK, digest
from src.project_local.lifecycle import Qwen25Context
from src.project_local.__main__ import main


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="cli-lifecycle-", dir=WORK)
        self.work = Path(self.temp.name) / "live-qwen25-2026-10-29-01"
        self.stack = contextlib.ExitStack()
        self.stack.enter_context(patch.object(ollama, "QWEN25_STATE", self.work))
        self.active = self.stack.enter_context(patch.object(ollama, "OllamaClient", side_effect=AssertionError("ACTIVE_CLIENT_FORBIDDEN")))
        self.network = self.stack.enter_context(patch.object(ollama, "exchange", side_effect=AssertionError("NETWORK_FORBIDDEN")))
        self.socket = self.stack.enter_context(patch("socket.create_connection", side_effect=AssertionError("SOCKET_FORBIDDEN")))
        self.preflight = self.stack.enter_context(patch("src.project_local.__main__.preflight", side_effect=AssertionError("PREFLIGHT_FORBIDDEN")))
        self.rid = str(uuid.uuid4())
        self.artifact = b"# SYNTHETIC CLI TEST DRAFT\nNo real output approval.\n"
        with contextlib.closing(App(work=self.work, client=Qwen25Context())) as app:
            self.binding = app.binding("alice", SOURCE.read_bytes())
            app.db.execute("INSERT INTO requests(id,actor,status,binding,dispatches,responses) VALUES(?,?,?,?,1,1)",
                           (self.rid, "alice", "draft", json.dumps(self.binding)))
            app.db.commit()
        (self.work / (self.rid + ".v1.md")).write_bytes(self.artifact)

    def tearDown(self):
        self.active.assert_not_called()
        self.network.assert_not_called()
        self.socket.assert_not_called()
        self.preflight.assert_not_called()
        self.stack.close()
        self.temp.cleanup()

    def run_cli(self, command, *extra, actor="alice"):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = main(["--actor", actor, "--release", ollama.QWEN25_RELEASE_ID, command, self.rid, *extra])
        return code, json.loads(output.getvalue())

    def approval_args(self):
        return ["--source-sha256", digest(SOURCE.read_bytes()), "--artifact-sha256", digest(self.artifact),
                "--expires", (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
                "--confirm", "I reviewed and approve these exact bytes"]

    def test_cli_review_explicit_synthetic_approval_close_reopen_repeat(self):
        code, review = self.run_cli("review")
        self.assertEqual(code, 0)
        self.assertEqual(review["draft"].encode(), self.artifact)
        self.assertEqual(review["status"], "draft")
        self.assertEqual(self.run_cli("repeat")[0], 2)
        code, approval = self.run_cli("approve", *self.approval_args())
        self.assertEqual((code, approval["status"]), (0, "approved"))
        before = (self.work / "state.sqlite3").read_bytes()
        code, result = self.run_cli("repeat")
        self.assertEqual((code, result["status"]), (0, "reused"))
        self.assertEqual(result["artifact"].encode(), self.artifact)
        self.assertEqual(self.run_cli("status")[1]["dispatches"], 1)
        self.assertEqual(self.run_cli("status")[1]["responses"], 1)
        self.assertEqual(self.run_cli("review")[1]["status"], "approved")
        self.assertEqual((self.work / "state.sqlite3").read_bytes(), before)

    def test_denied_before_app_or_protected_reads(self):
        with patch("src.project_local.__main__.App") as constructor:
            for command in ("review", "repeat", "status"):
                self.assertEqual(self.run_cli(command, actor="bob")[0], 2)
            self.assertEqual(self.run_cli("approve", *self.approval_args(), actor="bob")[0], 2)
            constructor.assert_not_called()

    def test_confirmation_hash_and_expiry_negatives_do_not_change_draft(self):
        original = (self.work / "state.sqlite3").read_bytes()
        valid = self.approval_args()
        for index, value in ((1, "wrong-source"), (3, "wrong-artifact"),
                             (5, "2020-01-01T00:00:00Z"), (5, "bad"), (7, "yes")):
            args = valid.copy()
            args[index] = value
            self.assertEqual(self.run_cli("approve", *args)[0], 2)
        self.assertEqual((self.work / "state.sqlite3").read_bytes(), original)

    def test_binding_mismatch_blocks_before_content_reads(self):
        for key, value in (("model", "qwen3:4b"), ("client", "substitute-local-model"),
                           ("source_sha256", "changed"), ("settings", {}), ("transport", {})):
            wrong = dict(self.binding, **{key: value})
            with contextlib.closing(App(work=self.work, existing=True)) as app:
                app.db.execute("UPDATE requests SET binding=? WHERE id=?", (json.dumps(wrong), self.rid))
                app.db.commit()
            with patch.object(App, "read", side_effect=AssertionError("PROTECTED_READ_FORBIDDEN")):
                self.assertEqual(self.run_cli("review")[0], 2)

    def test_mixed_or_inflight_state_stops_without_startup_mutation(self):
        with contextlib.closing(App(work=self.work, existing=True)) as app:
            app.db.execute("UPDATE requests SET status='in_flight' WHERE id=?", (self.rid,))
            app.db.commit()
        original = (self.work / "state.sqlite3").read_bytes()
        self.assertEqual(self.run_cli("review")[0], 2)
        self.assertEqual(self.run_cli("approve", *self.approval_args())[0], 2)
        self.assertEqual((self.work / "state.sqlite3").read_bytes(), original)

    def test_readonly_database_rejects_mutation_and_descriptor_has_no_dispatch(self):
        context = Qwen25Context()
        self.assertFalse(hasattr(context, "summarize"))
        self.assertFalse(hasattr(context, "claim_attempt"))
        with contextlib.closing(App(work=self.work, client=context, existing=True, readonly=True)) as app:
            with self.assertRaises(__import__("sqlite3").OperationalError):
                app.db.execute("UPDATE requests SET status='revoked'")

    def test_fixed_context_rejects_generation_preflight_revoke_paths_and_unknown(self):
        for command in ("request", "preflight"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(["--actor", "alice", "--release", ollama.QWEN25_RELEASE_ID, command]), 2)
        self.assertEqual(self.run_cli("revoke")[0], 2)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["--actor", "alice", "--release", "arbitrary-release", "review", self.rid])
            with self.assertRaises(SystemExit):
                main(["--actor", "alice", "--release", ollama.QWEN25_RELEASE_ID, "--substitute", "review", self.rid])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--actor", "alice", "--release", ollama.QWEN25_RELEASE_ID,
                                   "--live-state", str(self.work), "review", self.rid]), 2)

    def test_missing_state_does_not_create_database(self):
        absent = Path(self.temp.name) / "absent"
        with patch.object(ollama, "QWEN25_STATE", absent):
            self.assertEqual(self.run_cli("review")[0], 2)
        self.assertFalse(absent.exists())

    def test_expiry_tampering_and_wrong_approval_context_block(self):
        self.assertEqual(self.run_cli("approve", *self.approval_args())[0], 0)
        with contextlib.closing(App(work=self.work, existing=True)) as app:
            saved = json.loads(app.db.execute("SELECT approval FROM requests").fetchone()[0])
        for changed in (dict(saved, expires="2020-01-01T00:00:00Z"), dict(saved, model="wrong")):
            with contextlib.closing(App(work=self.work, existing=True)) as app:
                app.db.execute("UPDATE requests SET approval=?", (json.dumps(changed),))
                app.db.commit()
            with patch.object(App, "read", side_effect=AssertionError("PROTECTED_READ_FORBIDDEN")):
                self.assertEqual(self.run_cli("review")[0], 2)
                self.assertEqual(self.run_cli("repeat")[0], 2)
        with contextlib.closing(App(work=self.work, existing=True)) as app:
            app.db.execute("UPDATE requests SET approval=?", (json.dumps(saved),))
            app.db.commit()
        (self.work / (self.rid + ".v1.md")).write_bytes(b"changed fixture")
        self.assertEqual(self.run_cli("review")[0], 2)
        self.assertEqual(self.run_cli("repeat")[0], 2)

    def test_default_wrong_context_cannot_review_real_binding(self):
        # Redirect only the test's App factory, never an exposed CLI path override.
        factory = lambda **kwargs: App(work=self.work, **kwargs)
        with patch("src.project_local.__main__.App", side_effect=factory):
            with patch.object(App, "read", side_effect=AssertionError("PROTECTED_READ_FORBIDDEN")):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["--actor", "alice", "review", self.rid]), 2)
