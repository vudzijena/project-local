"""One-variable release settings; all HTTP is replaced in memory."""

import contextlib
import io
import json
import unittest
from unittest.mock import patch

import test_live as fixtures
from src.project_local import ollama, run_live_release
from src.project_local.app import App, Blocked
from src.project_local.client import SETTINGS, SubstituteClient


class TokenReleaseTests(unittest.TestCase):
    setUp = fixtures.LiveTests.setUp
    tearDown = fixtures.LiveTests.tearDown

    def patches(self):
        stack = contextlib.ExitStack()
        self.state = self.root / "live-diagnostic-2026-10-28-02"
        self.intent = self.root / "live-diagnostic-2026-10-28-02.intent.json"
        self.previous_intent = self.root / "previous-consumed.intent.json"
        stack.enter_context(patch.object(ollama, "TOKEN_DIAGNOSTIC_STATE", self.state))
        stack.enter_context(patch.object(ollama, "TOKEN_DIAGNOSTIC_INTENT", self.intent))
        stack.enter_context(patch.object(ollama, "DIAGNOSTIC_INTENT", self.previous_intent))
        return stack

    def test_only_new_identity_gets_2048(self):
        before = dict(SETTINGS)
        for release in (None, ollama.LEGACY_RELEASE_ID, ollama.DIAGNOSTIC_RELEASE_ID):
            self.assertEqual(ollama.release_options(release), before)
        expected = dict(before, num_predict=2048)
        self.assertEqual(ollama.release_options(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID), expected)
        self.assertEqual(SETTINGS, before)
        changed = ollama.release_options(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)
        changed["num_predict"] = 9999
        self.assertEqual(ollama.release_options(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)["num_predict"], 2048)

    def test_old_default_and_both_consumed_releases_block(self):
        with self.patches():
            ollama.RELEASE_INTENT.write_text("legacy preserved")
            self.previous_intent.write_text("previous preserved")
            self.intent.write_text("new consumed fixture")
            for release in (None, ollama.LEGACY_RELEASE_ID, ollama.DIAGNOSTIC_RELEASE_ID,
                            ollama.TOKEN_DIAGNOSTIC_RELEASE_ID):
                with patch.object(ollama, "preflight") as preflight:
                    with self.assertRaises(SystemExit):
                        run_live_release.main(release)
                    preflight.assert_not_called()
            self.assertEqual(ollama.RELEASE_INTENT.read_text(), "legacy preserved")
            self.assertEqual(self.previous_intent.read_text(), "previous preserved")

    def test_exact_paths_and_collisions_no_numbering(self):
        with self.patches():
            self.assertEqual(ollama.release_selection(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID),
                             (ollama.TOKEN_DIAGNOSTIC_RELEASE_ID, self.intent, self.state))
            self.state.mkdir()
            with patch.object(ollama, "preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)
                preflight.assert_not_called()
            self.assertFalse(self.intent.exists())
            with self.assertRaises(ollama.TransportError):
                ollama.release_selection("increment-1-diagnostic-2026-10-28-03")

    def test_payload_binding_provenance_and_intent_before_network(self):
        with self.patches():
            client = ollama.OllamaClient(fixtures.observations(), ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)
            with contextlib.closing(App(work=self.state, client=client)) as app:
                def inspect_dispatch(method, route, **kwargs):
                    payload = json.loads(kwargs["body"])
                    self.assertEqual(payload["options"], {"num_ctx":4096, "num_gpu":0, "temperature":0, "num_predict":2048})
                    self.assertNotIn("think", payload)
                    self.assertEqual(payload["prompt"], ollama.INSTRUCTION + app.source.read_bytes().decode("utf-8"))
                    self.assertFalse(payload["stream"])
                    self.assertEqual(payload["keep_alive"], "5m")
                    self.assertTrue(self.intent.exists())
                    binding = json.loads(app.db.execute("SELECT binding FROM requests").fetchone()[0])
                    self.assertEqual(binding["settings"], payload["options"])
                    self.assertEqual(binding["transport"]["requested_options"], payload["options"])
                self.connection.request.side_effect = inspect_dispatch
                self.connection.getresponse.return_value = fixtures.Response({"model":"qwen3:4b", "done":True, "response":"# synthetic final"})
                result = app.request("alice")
                self.assertFalse(result["approved"])
                self.assertEqual(app.status("alice", result["id"])["dispatches"], 1)
                with self.assertRaises(Blocked):
                    app.request("alice")
            self.connection.request.assert_called_once()

    def test_new_preflight_records_requested_2048_but_no_warmup(self):
        replies = [({"version":ollama.EXPECTED_VERSION}, {}),
                   ({"models":[{"name":"qwen3:4b", "digest":ollama.EXPECTED_DIGEST}]}, {}),
                   ({"models":[]}, {})]
        with patch.object(ollama, "exchange", side_effect=replies) as exchange:
            result = ollama.preflight(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)
        self.assertEqual(result["requested_settings"]["num_predict"], 2048)
        self.assertTrue(all(c.args[0] == "GET" for c in exchange.call_args_list))
        self.assertEqual(result["loaded_target_metadata"], {"loaded":False})

    def test_permission_denial_and_simulated_state_cannot_dispatch(self):
        with self.patches():
            with contextlib.closing(App(work=self.state, client=SubstituteClient())) as app:
                app.request("alice")
            with contextlib.closing(App(work=self.state, client=ollama.OllamaClient(fixtures.observations(), ollama.TOKEN_DIAGNOSTIC_RELEASE_ID))) as app:
                for actor in ("bob", "alice"):
                    with self.assertRaises(Blocked):
                        app.request(actor)
                self.assertEqual(app.reads, [])
            self.factory.assert_not_called()
            self.assertFalse(self.intent.exists())

    def test_new_runner_forwards_selected_preflight_and_preserves_fences(self):
        with self.patches():
            ollama.RELEASE_INTENT.write_text("legacy")
            self.previous_intent.write_text("previous")
            self.connection.getresponse.return_value = fixtures.Response({"model":"qwen3:4b", "done":True, "response":"", "thinking":"synthetic notes", "done_reason":"length"})
            with patch.object(run_live_release, "baseline_identity", return_value={"synthetic":"unchanged"}):
                with patch.object(ollama, "preflight", return_value=fixtures.observations()) as preflight:
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(run_live_release.main(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID), 2)
                    preflight.assert_called_once_with(release_id=ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)
            report = json.loads((self.state / "post-attempt.json").read_text())
            self.assertEqual(report["requests"][0]["status"], "unresolved")
            self.assertEqual(json.loads(report["requests"][0]["error"])["reason_code"], "FINAL_RESPONSE_EMPTY")
            self.assertTrue((self.state / "response-evidence/response.bin").exists())
            self.assertEqual(ollama.RELEASE_INTENT.read_text(), "legacy")
            self.assertEqual(self.previous_intent.read_text(), "previous")
            self.connection.request.assert_called_once()
