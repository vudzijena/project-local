"""No sockets or model calls: HTTPConnection is replaced with an in-memory fake."""

import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.project_local import ollama
from src.project_local.app import App, Blocked, SOURCE, WORK
from src.project_local.client import SubstituteClient
from src.project_local.__main__ import main


class Response:
    def __init__(self, value=None, status=200, headers=None, raw=None):
        self.raw = raw if raw is not None else json.dumps(value or {"version": "0.40.4"}).encode()
        self.status = status
        self.headers = headers or {"Content-Length": str(len(self.raw))}

    def getheader(self, key, default=None):
        return self.headers.get(key, default)

    def read1(self, amount):
        chunk, self.raw = self.raw[:amount], self.raw[amount:]
        return chunk


def observations():
    return {"version": ollama.EXPECTED_VERSION, "digest": ollama.EXPECTED_DIGEST,
            "model": ollama.MODEL,
            "loaded_target_metadata": {"loaded": False}}


class LiveTests(unittest.TestCase):
    def setUp(self):
        WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="live-tests-", dir=WORK)
        self.root = Path(self.temp.name)
        self.claim_patch = patch.object(ollama, "RELEASE_INTENT", self.root / "attempt.json")
        self.claim_patch.start()
        self.connection = Mock()
        self.connection.sock.dup.return_value = self.connection.sock
        self.connection.getresponse.return_value = Response()
        self.network = patch.object(ollama.http.client, "HTTPConnection", return_value=self.connection)
        self.factory = self.network.start()

    def tearDown(self):
        self.network.stop()
        self.claim_patch.stop()
        self.temp.cleanup()

    def test_fixed_destination_and_environment_proxy_ignored(self):
        with patch.dict("os.environ", {"HTTP_PROXY": "http://external.invalid", "ALL_PROXY": "http://external.invalid"}):
            result, _ = ollama.exchange("GET", "/api/version")
        self.assertEqual(result["version"], "0.40.4")
        self.assertEqual(self.factory.call_args.args, ("127.0.0.1", 11434))
        self.assertLessEqual(self.factory.call_args.kwargs["timeout"], 10)
        self.connection.request.assert_called_once()
        self.assertEqual(self.connection.request.call_args.args[:2], ("GET", "/api/version"))

    def test_unapproved_routes_and_deadlines_rejected_without_connection(self):
        for method, route in (("GET", "http://external.invalid"), ("POST", "/api/pull"),
                              ("POST", "/api/show"), ("GET", "/api/generate"),
                              ("GET", "//external.invalid/api/version")):
            with self.assertRaises(ollama.TransportError):
                ollama.exchange(method, route)
        for seconds in (0, -1, 11, 1200):
            with self.assertRaises(ollama.TransportError):
                ollama.exchange("GET", "/api/version", timeout=seconds)
        self.factory.assert_not_called()

    def test_redirect_no_follow_and_no_retry(self):
        self.connection.getresponse.return_value = Response(status=302, headers={"Location": "http://external.invalid"})
        with self.assertRaises(ollama.TransportError):
            ollama.exchange("GET", "/api/version")
        self.connection.request.assert_called_once()
        self.factory.assert_called_once()

    def test_connection_error_no_retry(self):
        self.connection.connect.side_effect = ConnectionRefusedError()
        with self.assertRaises(ConnectionRefusedError):
            ollama.exchange("GET", "/api/version")
        self.connection.connect.assert_called_once()
        self.connection.request.assert_not_called()

    def test_socket_timeout_no_retry(self):
        self.connection.getresponse.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            ollama.exchange("POST", "/api/generate", {}, timeout=1200)
        self.connection.request.assert_called_once()

    def test_total_deadline_not_reset_by_chunks(self):
        self.connection.getresponse.return_value = Response(raw=b"{}", headers={"Content-Length": "2"})
        with patch.object(ollama.time, "monotonic", side_effect=[0, 0, 0, 0, 0, 11]):
            with self.assertRaises(TimeoutError):
                ollama.exchange("GET", "/api/version")
        self.connection.request.assert_called_once()

    def test_watchdog_shuts_down_only_client_socket(self):
        callbacks = []
        timer = Mock()
        def fake_timer(seconds, callback):
            callbacks.append(callback)
            return timer
        def expire_on_read(amount):
            callbacks[0]()
            return b""
        self.connection.getresponse.return_value.read1 = expire_on_read
        with patch.object(ollama.threading, "Timer", side_effect=fake_timer):
            with self.assertRaises(TimeoutError):
                ollama.exchange("GET", "/api/version")
        self.connection.sock.shutdown.assert_called_once()
        timer.cancel.assert_called_once()
        timer.join.assert_called_once()

    def test_bounded_and_complete_response(self):
        cases = [Response(raw=b"x", headers={"Content-Length": str(ollama.BODY_LIMIT + 1)}),
                 Response(raw=b"x" * (ollama.BODY_LIMIT + 1), headers={"Transfer-Encoding": "chunked"}),
                 Response(raw=b"{}", headers={"Content-Length": "9"}),
                 Response(raw=b"{}", headers={"Content-Encoding": "gzip"}),
                 Response(raw=b"not json")]
        for response in cases:
            self.connection.getresponse.return_value = response
            with self.assertRaises((ollama.TransportError, ValueError)):
                ollama.exchange("GET", "/api/version")

    def test_preflight_gets_only_and_unloaded_is_not_warmed(self):
        replies = [({"version": ollama.EXPECTED_VERSION}, {}),
                   ({"models": [{"name": "qwen3:4b", "digest": ollama.EXPECTED_DIGEST}]}, {}),
                   ({"models": []}, {})]
        with patch.object(ollama, "exchange", side_effect=replies) as exchange:
            result = ollama.preflight()
        self.assertEqual(result["loaded_target_metadata"], {"loaded": False})
        self.assertEqual([c.args for c in exchange.call_args_list],
                         [("GET", "/api/version"), ("GET", "/api/tags"), ("GET", "/api/ps")])

    def test_preflight_mismatches_stop(self):
        good_tag = {"models": [{"name": "qwen3:4b", "digest": ollama.EXPECTED_DIGEST}]}
        for replies in (
            [({"version": "wrong"}, {})],
            [({"version": ollama.EXPECTED_VERSION}, {}), ({"models": []}, {})],
            [({"version": ollama.EXPECTED_VERSION}, {}), (good_tag, {}),
             ({"models": [{"name": "qwen3:4b", "size_vram": 100}]}, {})],
            [({"version": ollama.EXPECTED_VERSION}, {}), (good_tag, {}),
             ({"models": [{"name": "qwen3:4b", "context_length": 8192}]}, {})]):
            with patch.object(ollama, "exchange", side_effect=replies):
                with self.assertRaises(ollama.TransportError):
                    ollama.preflight()

    def test_single_attempt_claim_and_exact_payload(self):
        client = ollama.OllamaClient(observations())
        with self.assertRaises(ollama.TransportError):
            client.summarize("fictional")
        client.claim_attempt("test-id", "test-hash", self.root)
        result = {"model": "qwen3:4b", "done": True, "response": "# Real route fake response"}
        self.connection.getresponse.return_value = Response(result)
        returned = client.summarize("fictional")
        self.assertEqual(returned["text"], result["response"])
        payload = json.loads(self.connection.request.call_args.kwargs["body"])
        self.assertEqual(payload["options"], {"num_ctx": 4096, "num_gpu": 0, "temperature": 0, "num_predict": 768})
        self.assertIs(payload["stream"], False)
        self.assertEqual(payload["keep_alive"], "5m")
        self.assertEqual(payload["prompt"], ollama.INSTRUCTION + "fictional")
        self.assertLessEqual(self.factory.call_args.kwargs["timeout"], 1200)
        with self.assertRaises(ollama.TransportError):
            client.summarize("fictional")
        with self.assertRaises(FileExistsError):
            ollama.OllamaClient(observations()).claim_attempt("second", "hash", self.root)
        self.connection.request.assert_called_once()

    def test_committed_dispatch_before_network_and_unapproved_real_route_draft(self):
        work = self.root / "live-fresh"
        client = ollama.OllamaClient(observations())
        app = App(work=work, client=client)
        def check_dispatch(*args, **kwargs):
            with contextlib.closing(sqlite3.connect((work / "state.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
                row = db.execute("SELECT status, dispatches, approval FROM requests").fetchone()
                self.assertEqual(row, ("in_flight", 1, None))
            self.assertTrue(ollama.RELEASE_INTENT.exists())
        self.connection.request.side_effect = check_dispatch
        self.connection.getresponse.return_value = Response({"model": "qwen3:4b", "done": True, "response": "# fake transport response"})
        try:
            result = app.request("alice")
            self.assertFalse(result["approved"])
            self.assertEqual(app.status("alice", result["id"])["responses"], 1)
            self.assertIn("model_digest", app.review("alice", result["id"])["draft"])
        finally:
            app.close()

    def test_live_timeout_unresolved_and_restart_does_not_dispatch(self):
        work = self.root / "live-timeout"
        app = App(work=work, client=ollama.OllamaClient(observations()))
        self.connection.getresponse.side_effect = TimeoutError()
        try:
            with self.assertRaises(Blocked):
                app.request("alice")
            row = app.db.execute("SELECT id,status,dispatches,responses FROM requests").fetchone()
            self.assertEqual(tuple(row)[1:], ("unresolved", 1, 0))
        finally:
            app.close()
        with contextlib.closing(App(work=work, client=ollama.OllamaClient(observations()))) as restarted:
            with self.assertRaises(Blocked):
                restarted.request("alice")
        self.connection.request.assert_called_once()

    def test_fresh_state_separation_and_denial_no_source_read(self):
        with contextlib.closing(App(work=self.root / "live-denied", client=ollama.OllamaClient(observations()))) as app:
            with self.assertRaises(Blocked):
                app.request("bob")
            self.assertEqual(app.reads, [])
        work = self.root / "live-mixed"
        with contextlib.closing(App(work=work, client=SubstituteClient())) as app:
            app.request("alice")
        with contextlib.closing(App(work=work, client=ollama.OllamaClient(observations()))) as app:
            with self.assertRaises(Blocked):
                app.request("alice")
            self.assertEqual(app.reads, [])
        self.factory.assert_not_called()
        self.assertFalse(ollama.RELEASE_INTENT.exists())

    def test_live_default_directory_rejected(self):
        with contextlib.closing(App(work=self.root / "not-live", client=ollama.OllamaClient(observations()))) as app:
            with self.assertRaises(Blocked):
                app.request("alice")
        self.factory.assert_not_called()

    def test_cli_explicit_live_and_fresh_state_required(self):
        for args in (["request"], ["--live", "request"],
                     ["--live", "--live-state", str(self.root), "request"]):
            with patch("src.project_local.__main__.preflight") as preflight:
                with patch("src.project_local.__main__.App") as constructor:
                    if args == ["request"]:
                        constructor.return_value.request.side_effect = Blocked("disabled")
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(main(["--actor", "alice"] + args), 2)
                    preflight.assert_not_called()

    def test_runner_existing_release_stops_before_metadata_or_baseline(self):
        from src.project_local import run_live_release
        ollama.RELEASE_INTENT.write_text("test-only intent", encoding="utf-8")
        with patch.object(run_live_release, "baseline_identity") as baseline:
            with patch.object(ollama, "preflight") as preflight:
                with self.assertRaises(SystemExit):
                    run_live_release.main()
                baseline.assert_not_called()
                preflight.assert_not_called()

    def test_runner_preflight_failure_never_constructs_client_or_app(self):
        from src.project_local import run_live_release
        with patch.object(run_live_release, "baseline_identity", return_value={}):
            with patch.object(ollama, "preflight", side_effect=ollama.TransportError("test mismatch")):
                with patch.object(run_live_release, "App") as app:
                    with self.assertRaises(ollama.TransportError):
                        run_live_release.main()
                    app.assert_not_called()
        self.factory.assert_not_called()
