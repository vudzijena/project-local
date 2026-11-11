"""I13 fake-only release tests. All authorizations/approvals are SIMULATED."""

from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.project_local import summary_release as s, ollama
from src.project_local.app import Blocked, SOURCE, SOURCE_SHA256

ORIGINAL_EXCHANGE = ollama.exchange
FINAL = ("- Maya approved a workshop budget of 400 units.\n"
         "- Leo owns invitations due 20 October 2026.\n"
         "- Venue undecided; booking responsibility unassigned.\n"
         "- Next meeting: 22 October 2026.")


class FakeExchange:
    def __init__(self, response=None, *, error=None):
        self.response = response if response is not None else {
            "model": s.MODEL, "done": True, "response": FINAL, "thinking": "PRIVATE FAKE THINKING"}
        self.error = error
        self.calls = []

    def __call__(self, method, route, payload=None, **options):
        self.calls.append((method, route, payload, options.get("timeout")))
        if route == "/api/version":
            return {"version": s.VERSION}, {}
        if route == "/api/tags":
            return {"models": [{"name": s.MODEL, "digest": s.DIGEST}]}, {}
        if self.error is not None:
            if options.get("capture"):
                options["capture"](b'{"partial":', {"body_complete": False})
            raise self.error
        raw = json.dumps(self.response).encode("utf8")
        options["capture"](raw, {"body_complete": True, "response_bytes": len(raw),
                                 "response_sha256": s.sha(raw)})
        return self.response, {"response_bytes": len(raw), "response_sha256": s.sha(raw)}


def authorize(paths):
    """Test records are expressly SIMULATED and only under preparation-tests."""
    assert paths.simulated
    paths.releases.mkdir(parents=True, exist_ok=False)
    record = {"release_id": s.RELEASE_ID, "task_id": s.TASK_ID, "source_sha256": SOURCE_SHA256,
              "prompt_sha256": s.PROMPT_SHA, "payload_sha256": s.PAYLOAD_SHA,
              "context": s.context(paths), "ceilings": {"version_get": 1, "tags_get": 1, "generation_post": 1},
              "authority": "SIMULATED AUTHOR TEST ONLY",
              "expires": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()}
    paths.claim("authorization").write_text(json.dumps(record), encoding="utf8")
    return record


class SummaryFixture(unittest.TestCase):
    def setUp(self):
        s.TESTS.mkdir(parents=True, exist_ok=True)
        temp = self.enterContext(TemporaryDirectory(prefix="fake-", dir=s.TESTS))
        self.paths = s.Paths(Path(temp))
        self.fake = FakeExchange()
        self.release = s.Release(self.paths, transport=self.fake)
        self.stack = self.enterContext(ExitStack())
        self.guards = []
        for name in ("src.project_local.ollama.OllamaClient", "src.project_local.ollama.preflight",
                     "src.project_local.ollama.exchange", "src.project_local.client.SubstituteClient",
                     "http.client.HTTPConnection", "socket.create_connection"):
            guard = self.stack.enter_context(patch(name, side_effect=AssertionError("REAL SERVICE FORBIDDEN")))
            self.guards.append(guard)
            self.addCleanup(guard.assert_not_called)

    def authorize(self):
        return authorize(self.paths)

    def retain(self, label, *, extra=None):
        """Durable local fake evidence; never a live result or owner approval."""
        destination=s.TESTS/"captures"/str(uuid.uuid4())
        destination.mkdir(parents=True,exist_ok=False)
        for folder in (self.paths.releases,self.paths.summary/"response-evidence"):
            if folder.is_dir():
                for path in folder.iterdir():
                    if path.is_file():
                        target=destination/folder.name/path.name
                        target.parent.mkdir(exist_ok=True)
                        with target.open("xb") as stream:stream.write(path.read_bytes())
        for artifact in self.paths.summary.glob("*.v1.md"):
            with (destination/artifact.name).open("xb") as stream:stream.write(artifact.read_bytes())
        record={"label":label,"authority":"AUTHOR SIMULATED TEST ONLY; no owner approval/live evidence",
                "calls":self.release.calls,"fake_exchange_calls":[list(row[:2]) for row in self.fake.calls],
                "real_service_guard_counts":[guard.call_count for guard in self.guards],
                "extra":extra}
        (destination/"scenario.json").write_text(json.dumps(record,indent=2),encoding="utf8")
        return destination


class ReleaseTests(SummaryFixture):
    def generate(self):
        self.paths.summary.mkdir()
        return self.release.generate("alice", SOURCE.read_bytes().decode("utf8"))

    def test_exact_prompt_settings_two_gets_one_post_and_capture(self):
        self.authorize()
        text, observed = self.generate()
        self.assertEqual(text, FINAL)
        self.assertEqual([row[:2] for row in self.fake.calls],
                         [("GET", "/api/version"), ("GET", "/api/tags"), ("POST", "/api/generate")])
        payload = self.fake.calls[-1][2]
        self.assertEqual(s.sha(json.dumps(payload).encode()), s.PAYLOAD_SHA)
        self.assertEqual(s.sha(payload["prompt"].encode()), s.PROMPT_SHA)
        self.assertEqual(payload["options"], s.OPTIONS)
        self.assertEqual([row[3] for row in self.fake.calls], [10, 10, 1200])
        self.assertEqual(observed["observed_preflight"]["effective_settings"], "UNKNOWN")
        self.assertEqual(self.release.calls, {"version_get": 1, "tags_get": 1, "generation_post": 1, "generation_admissions": 1})
        capture = self.paths.summary / "response-evidence"
        self.assertEqual(json.loads((capture / "response.bin").read_bytes()), self.fake.response)
        self.assertEqual(json.loads((capture / "fields.json").read_bytes())["thinking"]["value"], "PRIVATE FAKE THINKING")
        before = {p.name: p.read_bytes() for p in self.paths.releases.iterdir()}
        with self.assertRaisesRegex(Blocked, "consumed"):
            s.Release(self.paths, transport=FakeExchange()).generate("alice", SOURCE.read_bytes().decode("utf8"))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.paths.releases.iterdir()})

    def test_production_disabled_and_invalid_admission_no_calls(self):
        with self.assertRaises(Blocked):
            s.Release().exchange("GET", "/api/version")
        with self.assertRaisesRegex(Blocked, "unreleased"):
            s.Release().validate("alice")
        with self.assertRaisesRegex(Blocked, "Fake transport"):
            s.Release(s.Paths(), transport=self.fake)
        with self.assertRaisesRegex(Blocked, "Denied"):
            self.release.validate("bob")
        with self.assertRaises(Blocked):
            self.release.validate("alice")
        record = self.authorize()
        for field, value in (("expires", "2000-01-01T00:00:00Z"), ("task_id", "wrong"),
                             ("ceilings", {"generation_post": 2}), ("authority", "")):
            changed = dict(record, **{field: value})
            self.paths.claim("authorization").write_text(json.dumps(changed))
            with self.assertRaises(Blocked):
                self.release.validate("alice")
        self.assertFalse(self.fake.calls)
        self.assertFalse(self.paths.summary.exists())

    def test_crash_claims_collision_and_no_metadata_retry(self):
        self.authorize()
        for label in ("preflight-started", "version-claimed", "tags-claimed", "generation-claimed", "closed"):
            self.paths.claim(label).write_text("{}")
            with self.assertRaisesRegex(Blocked, "consumed"):
                self.release.validate("alice")
            self.paths.claim(label).unlink()  # Negative fixture reset only; never production cleanup.
        self.assertFalse(self.fake.calls)
        with self.assertRaises(Blocked):
            self.release.exchange("GET", "/api/ps")
        with self.assertRaises(Blocked):
            self.release.generate("alice", "changed source")
        self.assertFalse(self.fake.calls)

    def test_identity_mismatch_blocks_before_post(self):
        self.authorize()
        original = self.release.transport
        def wrong(method, route, payload=None, **options):
            if route == "/api/version":
                return {"version": "changed"}, {}
            return original(method, route, payload, **options)
        self.release.transport = wrong
        with self.assertRaises(ollama.TransportError):
            self.generate()
        self.assertEqual(self.release.calls["generation_post"], 0)
        self.assertTrue(self.paths.claim("preflight-started").exists())
        self.assertTrue(self.paths.claim("closed").exists())
        with self.assertRaises(Blocked):
            self.release.validate("alice")

    def test_partial_timeout_capture_and_capture_collision_consume_release(self):
        self.authorize()
        self.fake.error = TimeoutError("SIMULATED timeout")
        with self.assertRaises(TimeoutError):
            self.generate()
        self.assertEqual((self.paths.summary / "response-evidence/response.bin").read_bytes(), b'{"partial":')
        self.assertTrue(self.paths.claim("generation-claimed").exists())
        self.assertEqual(json.loads(self.paths.claim("closed").read_text())["worker_cessation"], "UNKNOWN")
        with self.assertRaises(Blocked):
            self.release.validate("alice")
        self.retain("partial-timeout-no-retry")

    def test_existing_exchange_wire_rejections_with_fake_http_only(self):
        # Exercise the delivered transport body/deadline rules without a socket.
        class Sock:
            def dup(self): return self
            def settimeout(self, timeout): pass
            def close(self): pass
            def shutdown(self, mode): pass
        class Response:
            status = 200
            def __init__(self, body, headers):
                self.body, self.headers = body, headers
            def getheader(self, key, default=None): return self.headers.get(key, default)
            def read1(self, size):
                part, self.body = self.body[:size], self.body[size:]
                return part
        class Connection:
            def __init__(self, response): self.response, self.sock = response, Sock()
            def connect(self): pass
            def request(self, *args, **kwargs): pass
            def getresponse(self): return self.response
            def close(self): pass
        cases = [(b"{}", {"Content-Encoding": "gzip"}), (b"{}", {"Content-Length": "999999"}),
                 (b"{}", {"Content-Length": "4"}), (b"not-json", {}), (b"[]", {}),
                 (b"x" * 131073, {})]
        for body, headers in cases:
            with self.subTest(body=body, headers=headers):
                with patch("http.client.HTTPConnection", return_value=Connection(Response(body, headers))):
                    with self.assertRaises(ollama.TransportError):
                        ORIGINAL_EXCHANGE("POST", "/api/generate", {}, capture=lambda *args: None)
        for status in (302, 500):
            response=Response(b"{}",{});response.status=status
            with self.subTest(http_status=status):
                with patch("http.client.HTTPConnection",return_value=Connection(response)):
                    with self.assertRaises(ollama.TransportError):
                        ORIGINAL_EXCHANGE("POST","/api/generate",{},capture=lambda *args:None)

    def test_model_mismatch_and_capture_setup_collision(self):
        with TemporaryDirectory(dir=self.paths.root) as root:
            paths = s.Paths(Path(root));authorize(paths);paths.summary.mkdir()
            fake = FakeExchange()
            original = fake.__call__
            def wrong(method, route, payload=None, **options):
                if route == "/api/tags":
                    return {"models": [{"name": s.MODEL, "digest": "wrong"}]}, {}
                return original(method, route, payload, **options)
            release = s.Release(paths, transport=wrong)
            with self.assertRaises(ollama.TransportError):
                release.generate("alice", SOURCE.read_bytes().decode("utf8"))
            self.assertEqual(release.calls["generation_post"], 0)
        self.authorize()
        self.paths.summary.mkdir()
        (self.paths.summary / "response-evidence").mkdir()
        with self.assertRaises(FileExistsError):
            self.release.generate("alice", SOURCE.read_bytes().decode("utf8"))
        self.assertTrue(self.paths.claim("generation-claimed").exists())
        self.assertEqual(self.release.calls["generation_post"], 0)

    def test_outside_root_and_redirected_path_block_before_io(self):
        with self.assertRaises(Blocked):
            s.Paths(s.BASE.parent/"increment-1")
        with patch.object(Path,"resolve",return_value=s.BASE.parent):
            with self.assertRaisesRegex(Blocked,"redirected"):
                self.paths.check(self.paths.summary/"state.sqlite3")
