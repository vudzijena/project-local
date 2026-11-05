"""Offline I8 checks using disposable copies of the registered sources."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.project_local import handoff as h


class HandoffTests(unittest.TestCase):
    def setUp(self):
        real = h.ROOT
        work = real / ".local/project-local/increment-8"
        work.mkdir(parents=True, exist_ok=True)
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(dir=work))).resolve()
        for path in (h.DECISIONS, h.EVIDENCE):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((real / path).read_bytes())
        self.enterContext(patch.object(h, "ROOT", self.root))
        for name in ("socket.create_connection", "http.client.HTTPConnection", "subprocess.Popen"):
            guard = self.enterContext(patch(name, side_effect=AssertionError("External call forbidden")))
            self.addCleanup(guard.assert_not_called)

    def invoke(self, actor="alice", decision_id=h.DECISION_ID):
        out, err = StringIO(), StringIO()
        args = ["--actor", actor, decision_id] if actor is not None else [decision_id]
        with redirect_stdout(out), redirect_stderr(err):
            code = h.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_success_repeatable_read_only_and_attributed(self):
        snapshot = lambda: {p.relative_to(self.root): p.read_bytes()
                            for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        first = self.invoke()
        self.assertEqual(first, self.invoke())
        self.assertEqual(before, snapshot())
        code, output, err = first
        self.assertEqual((code, err), (0, ""))
        self.assertLess(len(output.split()), 420)
        for item in ("2026-11-03", "supplies-v1 and office-v1 only", "[29880,30783)",
                     "/approval_boundaries", "/owner_walkthrough", "/author/initial_failure",
                     "do not approve another result", "Owner-reported", "89 passed",
                     "simulated procedure and result approvals", "without test replay or app launch",
                     "Independent human reproduction remains unmet", "I4 closed with limitations",
                     "no execution authority", "fresh explicit owner assignment"):
            with self.subTest(item=item):
                self.assertIn(item, output)
        for excluded in ("origin/main", "wrong chat", "await separate authorization",
                         "8b7591074070188ee53b236db7c78ab853fb6ccb"):
            self.assertNotIn(excluded, output)

    def test_denied_actor_then_unknown_id_before_any_source_access(self):
        with patch.object(h, "reviewed_bytes", side_effect=AssertionError("Source access")) as read:
            for actor, decision in ((None, h.DECISION_ID), ("bob", h.DECISION_ID), ("Alice", "unknown")):
                code, out, err = self.invoke(actor, decision)
                self.assertEqual((code, out), (1, ""))
                self.assertIn("Denied", err)
            for decision in ("unknown", "I7-acceptance", "../decisions.md"):
                code, out, err = self.invoke("alice", decision)
                self.assertEqual((code, out), (1, ""))
                self.assertIn("Unknown decision ID", err)
            read.assert_not_called()

    def assert_review_required(self):
        with patch.object(h, "render", side_effect=AssertionError("Premature rendering")) as render:
            code, out, err = self.invoke()
            self.assertEqual((code, out), (1, ""))
            self.assertIn("review required", err)
            render.assert_not_called()

    def test_either_source_missing_or_same_size_changed(self):
        for relative in (h.DECISIONS, h.EVIDENCE):
            target = self.root / relative
            original = target.read_bytes()
            with self.subTest(source=relative):
                target.unlink()
                self.assert_review_required()
                target.write_bytes(b"X" + original[1:])
                self.assert_review_required()
                target.write_bytes(original)

    def test_superseded_delivered_snapshot_or_new_append_blocks(self):
        path = self.root / h.DECISIONS
        original = path.read_bytes()
        # Both variants retain the original registered acceptance passage.
        for version in (original[:30783], original + b"\n## I7 superseding decision\n"):
            path.write_bytes(version)
            self.assert_review_required()
