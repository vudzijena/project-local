"""Offline fake connections ONLY. All authorizations/claims are SIMULATED."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import hashlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src.project_local import ollama, version_diagnostic as d
from src.project_local.app import Blocked

WORK = d.TESTS / "version-diagnostic-offline-20261110"


class Response:
    def __init__(self, body=b'{"version":"0.40.4"}', *, status=200, headers=None, on_read=None):
        self.body = body
        self.status = status
        self.headers = headers if headers is not None else {"Content-Length": str(len(body))}
        self.on_read = on_read

    def getheader(self, key, default=None):
        return self.headers.get(key, default)

    def read1(self, amount):
        if self.on_read is not None:
            self.on_read()
        result, self.body = self.body[:amount], self.body[amount:]
        return result


class Connection:
    def __init__(self, response=None, error=None):
        self.response = response if response is not None else Response()
        self.error = error
        self.sock = Mock()
        self.sock.dup.return_value = self.sock
        self.requests = []
        self.closed = False

    def connect(self):
        if self.error is not None:
            raise self.error

    def request(self, *args, **kwargs):
        self.requests.append((args, kwargs))

    def getresponse(self):
        return self.response

    def close(self):
        self.closed = True


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        WORK.mkdir(parents=True, exist_ok=True)
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="SIMULATED-", dir=WORK))).resolve()
        self.paths = d.DiagnosticPaths(self.root)
        self.socket = self.enterContext(patch("socket.socket", side_effect=AssertionError("REAL SOCKET FORBIDDEN")))
        self.connect = self.enterContext(patch("socket.create_connection", side_effect=AssertionError("REAL CONNECTION FORBIDDEN")))
        self.network = self.enterContext(patch("http.client.HTTPConnection", side_effect=AssertionError("UNSTUBBED HTTP FORBIDDEN")))
        for guard in (self.socket, self.connect, self.network):
            self.addCleanup(guard.assert_not_called)

    def authorize(self):
        record = {
            "diagnostic_id": d.IDENTITY, "mode": "SIMULATED",
            "endpoint": "http://127.0.0.1:11434", "method": "GET", "route": "/api/version",
            "call_limit": 1, "deadline_seconds": 10, "body_limit": 131072,
            "metadata_limit": 8192, "exception_nodes": 4,
            "authority": "SIMULATED OFFLINE TEST ONLY",
            "expires": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        }
        self.paths.file("authorization.json").write_text(json.dumps(record), encoding="utf8")
        return record

    def invoke(self, connection):
        with patch("http.client.HTTPConnection", return_value=connection) as factory:
            outcome = d.run("alice", paths=self.paths, exchange=ollama.exchange)
        factory.assert_called_once()
        self.assertEqual(factory.call_args.args, ("127.0.0.1", 11434))
        self.assertLessEqual(factory.call_args.kwargs["timeout"], 10)
        return outcome

    def retain(self, label):
        destination = WORK / ("retained-" + label + "-" + self.root.name)
        destination.mkdir(exist_ok=False)
        for path in self.root.iterdir():
            if path.is_file():
                with (destination / path.name).open("xb") as stream:
                    stream.write(path.read_bytes())
        (destination / "OFFLINE-ONLY.txt").write_text("SIMULATED author fake-connection evidence. No live requests.\n")

    def test_success_exact_single_route_body_hash_and_second_call_blocks(self):
        self.authorize()
        conn = Connection()
        result = self.invoke(conn)
        self.assertEqual(result["status"], "response_received")
        self.assertEqual(result["version_if_safe"], "0.40.4")
        self.assertEqual(conn.requests[0][0], ("GET", "/api/version"))
        self.assertTrue(self.paths.file("claimed.json").exists())
        self.assertEqual(self.paths.file("response.bin").read_bytes(), b'{"version":"0.40.4"}')
        self.assertEqual(result["response"]["response_sha256"],
                         hashlib.sha256(self.paths.file("response.bin").read_bytes()).hexdigest())
        self.assertTrue(result["response"]["body_complete"])
        self.assertFalse(self.paths.file("exception.json").exists())
        with self.assertRaisesRegex(Blocked, "claimed"):
            d.run("alice", paths=self.paths, exchange=ollama.exchange)
        self.assertEqual(len(conn.requests), 1)
        self.retain("success")

    def test_refusal_sanitized_pre_response_errno_no_messages_or_paths(self):
        self.authorize()
        error = ConnectionRefusedError(10061, "SECRET password /private/path")
        error.winerror = 10061
        error.filename = "SECRET_FILENAME"
        conn = Connection(error=error)
        outcome = self.invoke(conn)
        self.assertEqual(outcome["status"], "unresolved")
        self.assertFalse(self.paths.file("response.bin").exists())
        captured = json.loads(self.paths.file("exception.json").read_bytes())
        self.assertEqual(captured["phase"], "connect")
        self.assertIsNone(captured["http_status"])
        self.assertIsNone(captured["response_bytes"])
        self.assertIsNone(captured["response_sha256"])
        self.assertEqual(captured["exception"]["nodes"][0]["errno"], 10061)
        self.assertEqual(captured["exception"]["nodes"][0]["winerror"], 10061)
        raw = self.paths.file("exception.json").read_text()
        for secret in ("SECRET", "/private", "password", "filename", "Authorization"):
            self.assertNotIn(secret, raw)
            self.assertNotIn(secret, self.paths.file("result.json").read_text())
        self.assertLessEqual(len(raw.encode()), 8192)
        self.assertFalse(conn.requests)
        self.retain("refusal")

    def test_non200_redirect_and_malformed_keep_body_before_rejection(self):
        for status, body in ((503, b"server failure"), (302, b"redirect body"), (200, b"not-json")):
            events = []
            conn = Connection(Response(body, status=status, headers={"Location": "SECRET_HEADER"}))
            with self.subTest(status=status), patch("http.client.HTTPConnection", return_value=conn):
                with self.assertRaises(ollama.TransportError):
                    ollama.exchange("GET", "/api/version", diagnostic=lambda event, value: events.append((event, value)))
            self.assertEqual([event for event, _ in events], ["response", "exception"])
            self.assertEqual(events[0][1]["raw"], body)
            self.assertEqual(events[0][1]["metadata"]["http_status"], status)
            self.assertNotIn("SECRET_HEADER", json.dumps(events[1][1]))
            self.assertEqual(len(conn.requests), 1)

    def test_oversize_keeps_only_bound_and_marks_truncated(self):
        self.authorize()
        conn = Connection(Response(b"x" * 131073, headers={"Content-Length": "131073"}))
        result = self.invoke(conn)
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(self.paths.file("response.bin").stat().st_size, 131072)
        self.assertTrue(result["response"]["truncated_to_bound"])
        self.assertFalse(result["response"]["body_complete"])
        self.assertLessEqual(self.paths.file("exception.json").stat().st_size, 8192)

    def test_whole_network_deadline_not_reset_and_partial_timeout_captured(self):
        clock = [0.0]
        def tick():
            clock[0] += 3
        events = []
        conn = Connection(Response(b"x" * 40000, headers={}, on_read=tick))
        with patch("http.client.HTTPConnection", return_value=conn), \
             patch.object(ollama.time, "monotonic", side_effect=lambda: clock[0]):
            with self.assertRaises(TimeoutError):
                ollama.exchange("GET", "/api/version", diagnostic=lambda event, value: events.append((event, value)))
        self.assertEqual([event for event, _ in events], ["response", "exception"])
        self.assertTrue(events[-1][1]["deadline_expired"])
        self.assertGreaterEqual(events[-1][1]["elapsed_seconds"], 10)
        self.assertFalse(events[0][1]["metadata"]["body_complete"])
        self.assertTrue(conn.closed)
        conn.sock.close.assert_called()

    def test_chain_limits_context_cycles_and_numeric_only(self):
        errors = [RuntimeError("SECRET" + str(i)) for i in range(8)]
        for first, second in zip(errors, errors[1:]):
            first.__cause__ = second
        errors[0].__context__ = errors[2]
        data = ollama.sanitized_exception(errors[0])
        self.assertEqual(len(data["nodes"]), 4)
        self.assertTrue(data["chain_truncated"])
        self.assertNotIn("SECRET", json.dumps(data))
        errors[0].__cause__ = errors[0]
        errors[0].__context__ = None
        errors[0].errno = True
        errors[0].winerror = "SECRET"
        data = ollama.sanitized_exception(errors[0])
        self.assertTrue(data["cycle_detected"])
        self.assertEqual(len(data["nodes"]), 1)
        self.assertIsNone(data["nodes"][0]["errno"])
        self.assertIsNone(data["nodes"][0]["winerror"])
        with self.assertRaises(ValueError):
            ollama.sanitized_exception(errors[0], max_nodes=5)

    def test_capture_failure_consumes_claim_without_overwrite_or_retry(self):
        self.authorize()
        def collision():
            if not self.paths.file("response.bin").exists():
                self.paths.file("response.bin").write_bytes(b"KEEP EXISTING")
        conn = Connection(Response(on_read=collision))
        result = self.invoke(conn)
        self.assertEqual(result["status"], "unresolved")
        self.assertTrue(result["capture_failure"])
        self.assertEqual(self.paths.file("response.bin").read_bytes(), b"KEEP EXISTING")
        self.assertTrue(self.paths.file("claimed.json").exists())
        with self.assertRaises(Blocked):
            d.run("alice", paths=self.paths, exchange=ollama.exchange)
        self.assertEqual(len(conn.requests), 1)
        events = []
        def failing(event, value):
            events.append(event)
            raise OSError("SECRET capture path")
        with patch("http.client.HTTPConnection", return_value=Connection()):
            with self.assertRaises(ollama.CaptureError):
                ollama.exchange("GET", "/api/version", diagnostic=failing)
        self.assertEqual(events, ["response"])

    def test_default_off_denied_routes_quota_and_collisions_before_connection(self):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(d.main(["--actor", "alice"]), 1)
        self.assertFalse(d.PRODUCTION.exists())
        with self.assertRaisesRegex(Blocked, "Denied"):
            d.run("bob", paths=Mock(), exchange=Mock())
        for method, path, timeout in (("GET", "/api/tags", 10), ("GET", "/api/ps", 10),
                                      ("POST", "/api/generate", 10), ("GET", "/api/version", 9)):
            with self.subTest(method=method, path=path), self.assertRaises(ollama.TransportError):
                ollama.exchange(method, path, {} if method == "POST" else None,
                                timeout=timeout, diagnostic=lambda *a: None)
        self.authorize()
        for name in ("claimed.json", "result.json", "response.bin", "exception.json"):
            self.paths.file(name).write_bytes(b"EXISTING")
            with self.assertRaises(Blocked):
                d.run("alice", paths=self.paths, exchange=ollama.exchange)
            self.assertEqual(self.paths.file(name).read_bytes(), b"EXISTING")
            self.paths.file(name).unlink()  # Reset only this offline negative fixture.

    def test_missing_changed_authorization_and_path_redirection(self):
        with self.assertRaises(Blocked):
            d.run("alice", paths=self.paths, exchange=ollama.exchange)
        record = self.authorize()
        for change in ({"call_limit": 2}, {"route": "/api/tags"}, {"mode": "LIVE"},
                       {"expires": "2000-01-01T00:00:00Z"}, {"authority": ""}, {"authority": "   "}):
            self.paths.file("authorization.json").write_text(json.dumps(dict(record, **change)))
            with self.subTest(change=change), self.assertRaises(Blocked):
                d.run("alice", paths=self.paths, exchange=ollama.exchange)
        with patch.object(Path, "resolve", return_value=d.BASE.parent):
            with self.assertRaises(Blocked):
                self.paths.file("claimed.json")
        with self.assertRaises(Blocked):
            d.DiagnosticPaths(d.BASE.parent / "increment-1")
