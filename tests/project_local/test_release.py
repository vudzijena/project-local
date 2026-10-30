"""Fixed selection only, using synthetic state and the existing hard HTTP mock."""

import contextlib
import json
import unittest
from unittest.mock import patch

import test_live as fixtures
from src.project_local import ollama, run_live_release
from src.project_local.app import App, Blocked
from src.project_local.client import SubstituteClient


class ReleaseTests(unittest.TestCase):
    setUp = fixtures.LiveTests.setUp
    tearDown = fixtures.LiveTests.tearDown

    def patches(self):
        stack = contextlib.ExitStack()
        self.state = self.root / "live-diagnostic-2026-10-28-01"
        self.intent = self.root / "live-diagnostic-2026-10-28-01.intent.json"
        stack.enter_context(patch.object(ollama, "DIAGNOSTIC_STATE", self.state))
        stack.enter_context(patch.object(ollama, "DIAGNOSTIC_INTENT", self.intent))
        return stack

    def test_default_and_explicit_legacy_still_stop_at_consumed_fence(self):
        ollama.RELEASE_INTENT.write_text("preserved synthetic legacy intent")
        for identity in (None, ollama.LEGACY_RELEASE_ID):
            with patch.object(ollama, "preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main(identity)
                preflight.assert_not_called()
        self.assertEqual(ollama.RELEASE_INTENT.read_text(), "preserved synthetic legacy intent")

    def test_unknown_identity_and_paths_not_accepted(self):
        for value in ("new-auto-02", "../other.intent.json", "http://external.invalid", ""):
            with self.assertRaises(ollama.TransportError):
                ollama.release_selection(value)
        self.factory.assert_not_called()

    def test_exact_diagnostic_selection_with_legacy_fence_preserved(self):
        with self.patches():
            ollama.RELEASE_INTENT.write_text("legacy unchanged")
            client = ollama.OllamaClient(fixtures.observations(), ollama.DIAGNOSTIC_RELEASE_ID)
            self.assertEqual(client.required_state, self.state)
            self.assertEqual(client.intent_path, self.intent)
            self.assertEqual(client.provenance()["release_id"], ollama.DIAGNOSTIC_RELEASE_ID)
            with self.assertRaises(ollama.TransportError):
                client.claim_attempt("test", "hash", self.root / "live-other")
            self.assertFalse(self.intent.exists())
            self.state.mkdir()
            client.claim_attempt("test", "hash", self.state)
            self.assertEqual(json.loads(self.intent.read_text())["release_id"], ollama.DIAGNOSTIC_RELEASE_ID)
            self.assertEqual(ollama.RELEASE_INTENT.read_text(), "legacy unchanged")
            with self.assertRaises(FileExistsError):
                ollama.OllamaClient(fixtures.observations(), ollama.DIAGNOSTIC_RELEASE_ID).claim_attempt("another", "hash", self.state)

    def test_state_collision_stops_before_metadata(self):
        with self.patches():
            self.state.mkdir()
            with patch.object(ollama, "preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main(ollama.DIAGNOSTIC_RELEASE_ID)
                preflight.assert_not_called()
            self.assertFalse(self.intent.exists())

    def test_intent_collision_blocks_even_when_state_is_absent(self):
        with self.patches():
            self.intent.write_text("consumed test intent")
            with patch.object(ollama, "preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main(ollama.DIAGNOSTIC_RELEASE_ID)
                preflight.assert_not_called()
            self.assertFalse(self.state.exists())

    def test_permission_denial_no_claim_reads_or_dispatch(self):
        with self.patches():
            with contextlib.closing(App(work=self.state, client=ollama.OllamaClient(fixtures.observations(), ollama.DIAGNOSTIC_RELEASE_ID))) as app:
                with self.assertRaises(Blocked):
                    app.request("bob")
                self.assertEqual(app.reads, [])
            self.assertFalse(self.intent.exists())
            self.factory.assert_not_called()

    def test_simulated_state_cannot_be_reused_under_diagnostic_release(self):
        with self.patches():
            with contextlib.closing(App(work=self.state, client=SubstituteClient())) as app:
                app.request("alice")
            with contextlib.closing(App(work=self.state, client=ollama.OllamaClient(fixtures.observations(), ollama.DIAGNOSTIC_RELEASE_ID))) as app:
                with self.assertRaises(Blocked):
                    app.request("alice")
                self.assertEqual(app.reads, [])
            self.factory.assert_not_called()
            self.assertFalse(self.intent.exists())

    def test_runner_uses_exact_release_and_state_once_with_capture(self):
        with self.patches():
            ollama.RELEASE_INTENT.write_text("legacy preserved")
            def before_dispatch(*args, **kwargs):
                self.assertTrue(self.intent.exists())
                self.assertTrue((self.state / "state.sqlite3").exists())
            self.connection.request.side_effect = before_dispatch
            self.connection.getresponse.return_value = fixtures.Response({"model": "qwen3:4b", "done": True, "response": "# synthetic final"})
            with patch.object(run_live_release, "baseline_identity", return_value={"synthetic": "unchanged"}):
                with patch.object(ollama, "preflight", return_value=fixtures.observations()):
                    with contextlib.redirect_stdout(__import__("io").StringIO()):
                        self.assertEqual(run_live_release.main(ollama.DIAGNOSTIC_RELEASE_ID), 0)
            report = json.loads((self.state / "post-attempt.json").read_text())
            self.assertEqual(report["release_id"], ollama.DIAGNOSTIC_RELEASE_ID)
            self.assertEqual(report["requests"][0]["dispatches"], 1)
            self.assertEqual(report["requests"][0]["responses"], 1)
            self.assertIsNone(report["requests"][0]["approval"])
            self.assertTrue((self.state / "response-evidence/response.bin").exists())
            self.assertEqual(ollama.RELEASE_INTENT.read_text(), "legacy preserved")
            with self.assertRaises(SystemExit):
                run_live_release.main(ollama.DIAGNOSTIC_RELEASE_ID)
            self.connection.request.assert_called_once()
