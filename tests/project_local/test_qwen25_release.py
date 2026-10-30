"""Fixed Qwen2.5 release: synthetic metadata and hard mocked HTTP only."""

import contextlib
import io
import json
import unittest
from unittest.mock import patch

import test_live as fixtures
from src.project_local import ollama, run_live_release
from src.project_local.app import App, Blocked
from src.project_local.client import MODEL, SETTINGS, SubstituteClient


def qwen25_observations():
    return dict(fixtures.observations(), model=ollama.QWEN25_MODEL, digest=ollama.QWEN25_DIGEST)


class Qwen25ReleaseTests(unittest.TestCase):
    setUp = fixtures.LiveTests.setUp
    tearDown = fixtures.LiveTests.tearDown

    def patches(self):
        stack = contextlib.ExitStack()
        self.state = self.root / "live-qwen25-2026-10-29-01"
        self.intent = self.root / "live-qwen25-2026-10-29-01.intent.json"
        stack.enter_context(patch.object(ollama, "QWEN25_STATE", self.state))
        stack.enter_context(patch.object(ollama, "QWEN25_INTENT", self.intent))
        return stack

    def test_fixed_model_digest_options_and_global_preservation(self):
        self.assertEqual(MODEL, "qwen3:4b")
        for identity in (None, ollama.LEGACY_RELEASE_ID, ollama.DIAGNOSTIC_RELEASE_ID, ollama.TOKEN_DIAGNOSTIC_RELEASE_ID):
            self.assertEqual(ollama.release_model(identity), (MODEL, ollama.EXPECTED_DIGEST))
        self.assertEqual(ollama.release_model(ollama.QWEN25_RELEASE_ID), (ollama.QWEN25_MODEL, ollama.QWEN25_DIGEST))
        self.assertEqual(ollama.release_options(ollama.QWEN25_RELEASE_ID), dict(SETTINGS))
        self.assertEqual(SETTINGS["num_predict"], 768)
        self.assertEqual(ollama.release_options(ollama.TOKEN_DIAGNOSTIC_RELEASE_ID)["num_predict"], 2048)
        with self.assertRaises(ollama.TransportError):
            ollama.release_model("qwen2.5:arbitrary")

    def test_constructor_rejects_wrong_digest_or_model_without_network(self):
        with self.assertRaises(ollama.TransportError):
            ollama.OllamaClient(fixtures.observations(), ollama.QWEN25_RELEASE_ID)
        wrong = dict(qwen25_observations(), model="qwen3:4b")
        with self.assertRaises(ollama.TransportError):
            ollama.OllamaClient(wrong, ollama.QWEN25_RELEASE_ID)
        self.factory.assert_not_called()

    def test_payload_binding_intent_provenance_and_response_are_new_model(self):
        with self.patches():
            client = ollama.OllamaClient(qwen25_observations(), ollama.QWEN25_RELEASE_ID)
            with contextlib.closing(App(work=self.state, client=client)) as app:
                def inspect_dispatch(*args, **kwargs):
                    payload = json.loads(kwargs["body"])
                    self.assertEqual(payload["model"], ollama.QWEN25_MODEL)
                    self.assertEqual(payload["options"], {"num_ctx":4096,"num_gpu":0,"temperature":0,"num_predict":768})
                    self.assertFalse(payload["stream"])
                    self.assertEqual(payload["keep_alive"], "5m")
                    self.assertNotIn("think", payload)
                    self.assertEqual(payload["prompt"], ollama.INSTRUCTION + app.source.read_bytes().decode())
                    binding = json.loads(app.db.execute("SELECT binding FROM requests").fetchone()[0])
                    self.assertEqual(binding["model"], ollama.QWEN25_MODEL)
                    self.assertEqual(binding["transport"]["model_digest"], ollama.QWEN25_DIGEST)
                    self.assertEqual(binding["settings"], payload["options"])
                    self.assertEqual(json.loads(self.intent.read_text())["model_digest"], ollama.QWEN25_DIGEST)
                self.connection.request.side_effect = inspect_dispatch
                self.connection.getresponse.return_value = fixtures.Response({"model":ollama.QWEN25_MODEL,"done":True,"response":"# fictional final"})
                result = app.request("alice")
                self.assertFalse(result["approved"])
                self.assertEqual(client.last_response["model"], ollama.QWEN25_MODEL)
                with self.assertRaises(Blocked):
                    app.request("alice")
            self.connection.request.assert_called_once()

    def test_wrong_response_model_is_rejected_and_captured(self):
        with self.patches():
            client = ollama.OllamaClient(qwen25_observations(), ollama.QWEN25_RELEASE_ID)
            self.connection.getresponse.return_value = fixtures.Response({"model":"qwen3:4b","done":True,"response":"wrong model"})
            with contextlib.closing(App(work=self.state, client=client)) as app:
                with self.assertRaises(Blocked) as error:
                    app.request("alice")
                self.assertEqual(error.exception.code, "RESPONSE_MODEL_MISMATCH")
                row = app.db.execute("SELECT status,approval FROM requests").fetchone()
                self.assertEqual(tuple(row), ("unresolved", None))
            self.assertTrue((self.state / "response-evidence/response.bin").exists())

    def test_preflight_selects_only_exact_target_digest_and_never_warms(self):
        replies = [({"version":ollama.EXPECTED_VERSION},{}),
                   ({"models":[{"name":MODEL,"digest":ollama.EXPECTED_DIGEST},
                               {"name":ollama.QWEN25_MODEL,"digest":ollama.QWEN25_DIGEST}]},{}),
                   ({"models":[]},{})]
        with patch.object(ollama,"exchange",side_effect=replies) as exchange:
            result = ollama.preflight(ollama.QWEN25_RELEASE_ID)
        self.assertEqual(result["model"], ollama.QWEN25_MODEL)
        self.assertEqual(result["digest"], ollama.QWEN25_DIGEST)
        self.assertEqual(result["requested_settings"]["num_predict"],768)
        self.assertTrue(all(c.args[0] == "GET" for c in exchange.call_args_list))

    def test_permission_and_simulated_separation_no_claim_or_reads(self):
        with self.patches():
            with contextlib.closing(App(work=self.state,client=SubstituteClient())) as app:
                app.request("alice")
            with contextlib.closing(App(work=self.state,client=ollama.OllamaClient(qwen25_observations(),ollama.QWEN25_RELEASE_ID))) as app:
                for actor in ("bob","alice"):
                    with self.assertRaises(Blocked):
                        app.request(actor)
                self.assertEqual(app.reads,[])
            self.assertFalse(self.intent.exists())
            self.factory.assert_not_called()

    def test_collisions_stop_before_preflight_and_no_path_fallback(self):
        with self.patches():
            self.state.mkdir()
            with patch.object(ollama,"preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main(ollama.QWEN25_RELEASE_ID)
                preflight.assert_not_called()
            self.assertFalse(self.intent.exists())

    def test_runner_uses_new_release_once_and_stays_unapproved(self):
        with self.patches():
            self.connection.getresponse.return_value=fixtures.Response({"model":ollama.QWEN25_MODEL,"done":True,"response":"# synthetic final"})
            with patch.object(run_live_release,"baseline_identity",return_value={"synthetic":"unchanged"}):
                with patch.object(ollama,"preflight",return_value=qwen25_observations()) as preflight:
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(run_live_release.main(ollama.QWEN25_RELEASE_ID),0)
                    preflight.assert_called_once_with(release_id=ollama.QWEN25_RELEASE_ID)
            report=json.loads((self.state/"post-attempt.json").read_text())
            self.assertIsNone(report["requests"][0]["approval"])
            self.assertEqual(report["requests"][0]["dispatches"],1)
            self.assertEqual(report["requests"][0]["responses"],1)
            with self.assertRaises(SystemExit):
                run_live_release.main(ollama.QWEN25_RELEASE_ID)
            self.connection.request.assert_called_once()
