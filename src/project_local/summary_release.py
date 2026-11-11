"""Fixed I13 release/capture adapter. Production live execution is disabled by default."""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .app import Blocked, ROOT, SOURCE_SHA256, expiry
from . import ollama

BASE = ROOT / ".local/project-local/increment-13"
TESTS = BASE / "preparation-tests"
RELEASE_ID = "increment-13-meeting-2026-11-09-01"
TASK_ID = "f7152fd8-bbf9-43e5-9e17-7ed47c835bac"
MODEL = "qwen2.5:3b-instruct-q4_K_M"
DIGEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"
VERSION = "0.40.4"
OPTIONS = {"num_ctx": 4096, "num_gpu": 0, "temperature": 0, "num_predict": 768}
INSTRUCTION_SHA = "a3124e6460204d29096685ea1574dac4fe2f7bbfc944893cf61d3855fa32fac8"
PROMPT_SHA = "a021239d12d0f06a0c02177c18b7cad560288ece7d9294e23ab131fc6bcd17cd"
PAYLOAD_SHA = "cb51e5a0b9bfca06f3bc2f2393995f96f790468968b904733186a1bc496a803a"
PREFIX = "meeting-20261109-01"


def sha(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class ReleaseProfile:
    release_id: str
    task_id: str
    root: Path
    prefix: str
    enhanced_capture: bool = False


LEGACY_PROFILE = ReleaseProfile(RELEASE_ID, TASK_ID, BASE, PREFIX)
FRESH_PROFILE = ReleaseProfile("increment-13-meeting-2026-11-10-02",
                               "405a519e-df2a-4b85-8477-672b526068f4",
                               BASE / "meeting-live-20261110-02", "meeting-20261110-02", True)


@dataclass(frozen=True)
class Paths:
    root: Path = BASE
    profile: ReleaseProfile = LEGACY_PROFILE

    def __post_init__(self):
        if self.profile not in (LEGACY_PROFILE, FRESH_PROFILE):
            raise Blocked("Unregistered release profile.")
        root = Path(self.root).absolute()
        if root == BASE and self.profile == FRESH_PROFILE:
            root = self.profile.root
        if root.resolve() != root or (root != self.profile.root and not root.is_relative_to(TESTS)):
            raise Blocked("I13 state must use its assigned isolated root.")
        object.__setattr__(self, "root", root)

    @property
    def simulated(self):
        return self.root.is_relative_to(TESTS)

    @property
    def csv(self):
        return self.root / "csv"

    @property
    def summary(self):
        return self.root / "meeting-summary-01"

    @property
    def releases(self):
        return self.root / "releases"

    def claim(self, label):
        return self.releases / (self.profile.prefix + "." + label + ".json")

    def check(self, path):
        if path.resolve() != path.absolute() or not path.absolute().is_relative_to(self.root):
            raise Blocked("I13 path redirected or outside its assigned scope.")
        return path


def context(paths):
    return {"release_id": paths.profile.release_id, "endpoint": "http://127.0.0.1:11434",
            "model": MODEL, "model_digest": DIGEST, "ollama_version": VERSION,
            "prompt_version": "five-fact-markdown-v1", "instruction_sha256": INSTRUCTION_SHA,
            "prompt_sha256": PROMPT_SHA, "requested_options": dict(OPTIONS),
            "payload_sha256": PAYLOAD_SHA,
            "stream": False, "keep_alive": "5m", "deadline_seconds": 1200,
            "mode": "SIMULATED" if paths.simulated else "LIVE"}


class Release:
    """A fake transport is accepted ONLY inside preparation-tests.

    live_enabled is a separate capability gate, false in the shipped desktop.
    A future owner live release must explicitly enable it AND supply the reviewed
    authorization record. Merely placing a file or opening the UI cannot dispatch.
    """

    def __init__(self, paths=None, *, transport=None, live_enabled=False):
        self.paths = paths if paths is not None else Paths()
        if transport is not None and not self.paths.simulated:
            raise Blocked("Fake transport is restricted to I13 preparation-tests.")
        if live_enabled and self.paths.simulated:
            raise Blocked("Live execution cannot use test state.")
        self.transport = transport
        self.live_enabled = live_enabled
        self.calls = {"version_get": 0, "tags_get": 0, "generation_post": 0, "generation_admissions": 0}
        self.last_response = None
        self.active = False

    def validate(self, actor):
        if actor != "alice":
            raise Blocked("Denied: unauthorized fictional profile.")
        if self.transport is None and not self.live_enabled:
            raise Blocked("I13 live metadata/generation is unreleased.")
        path = self.paths.check(self.paths.claim("authorization"))
        try:
            with path.open("rb") as stream:
                raw = stream.read(8193)
            if len(raw) > 8192:
                raise ValueError()
            record = json.loads(raw)
            expected = {"release_id": self.paths.profile.release_id, "task_id": self.paths.profile.task_id,
                        "source_sha256": SOURCE_SHA256, "prompt_sha256": PROMPT_SHA,
                        "payload_sha256": PAYLOAD_SHA, "context": context(self.paths),
                        "ceilings": {"version_get": 1, "tags_get": 1, "generation_post": 1},
                        "authority": record["authority"], "expires": record["expires"]}
            if (json.dumps(record, sort_keys=True) != json.dumps(expected, sort_keys=True) or
                    not isinstance(record["expires"], str) or not isinstance(record["authority"], str) or
                    not record["authority"].strip() or expiry(record["expires"]) <= datetime.now(timezone.utc)):
                raise ValueError()
        except (OSError, ValueError, TypeError, KeyError):
            raise Blocked("Missing or invalid explicit I13 release; no calls.") from None
        for name in ("preflight-started", "version-claimed", "tags-claimed", "generation-claimed", "closed"):
            if self.paths.claim(name).exists() or self.paths.claim(name).is_symlink():
                raise Blocked("I13 release consumed or ambiguous; no retry.")
        if self.paths.profile.enhanced_capture and self.paths.check(self.paths.releases / (self.paths.profile.prefix + ".http-evidence")).exists():
            raise Blocked("Preflight capture destination collision; no calls.")
        self.authorization_sha256 = sha(raw)
        return record

    def write(self, path, value, limit=16384):
        self.paths.check(path)
        data = json.dumps(value, sort_keys=True).encode("utf-8")
        ollama.evidence_write(path, data, limit, "EVIDENCE_METADATA_WRITE_FAILED")

    def reserve(self, label, **data):
        self.write(self.paths.claim(label), dict(release_id=self.paths.profile.release_id, task_id=self.paths.profile.task_id,
                                               mode=context(self.paths)["mode"], **data))

    def exchange(self, method, route, payload=None, *, on_invocation=None, **options):
        labels = {("GET", "/api/version"): "version_get", ("GET", "/api/tags"): "tags_get",
                  ("POST", "/api/generate"): "generation_post"}
        label = labels.get((method, route))
        if (not self.active or (self.transport is None and not self.live_enabled) or
                label is None or self.calls[label] >= 1):
            raise Blocked("I13 transport route/quota rejected.")
        self.calls[label] += 1  # Actual application transport invocation, not a fence count.
        if on_invocation is not None:
            on_invocation()
        transport = self.transport if self.transport is not None else ollama.exchange
        if self.paths.profile.enhanced_capture:
            result = self.captured_exchange(transport, method, route, payload, options)
        else:
            result = transport(method, route, payload, **options)
        # Real exchange enforces wire bounds; enforce fake/decoded payload bounds too.
        if len(json.dumps(result[0]).encode("utf-8")) > ollama.BODY_LIMIT:
            raise ollama.TransportError("Response exceeds bound.", code="RESPONSE_TOO_LARGE")
        return result

    def captured_exchange(self, transport, method, route, payload, options):
        """Fresh-profile evidence only; no retries or legacy-global changes."""
        import time
        started = time.monotonic()
        label = "version" if route == "/api/version" else "tags" if route == "/api/tags" else "generation"
        folder = self.paths.check(self.paths.releases / (self.paths.profile.prefix + ".http-evidence"))
        if not folder.is_dir():
            raise Blocked("Preflight evidence destination missing; no invocation.")
        options = dict(options)

        def raw_capture(raw, metadata):
            ollama.evidence_write(self.paths.check(folder / (label + ".bin")), raw, 131072,
                                  "EVIDENCE_RAW_WRITE_FAILED")
            self.write(folder / (label + ".transport.json"), metadata, 8192)

        def diagnostic(event, value):
            if event == "response":
                raw_capture(value["raw"], value["metadata"])
            elif event == "exception":
                self.write(folder / (label + ".exception.json"), value, 8192)
            else:
                raise ollama.CaptureError("Unexpected evidence event.")

        if method == "GET":
            if route == "/api/version":
                options["diagnostic"] = diagnostic
            else:
                options["capture"] = raw_capture
        try:
            result = transport(method, route, payload, **options)
            self.write(folder / (label + ".outcome.json"), {
                "route": route, "method": method, "application_invocations": 1,
                "elapsed_seconds": time.monotonic() - started, "transport": result[1],
                "worker_cessation": "UNKNOWN"}, 8192)
            return result
        except Exception as error:
            # No unrestricted message/traceback/environment/path capture.
            self.write(folder / (label + ".failure.json"), {
                "route": route, "method": method, "application_invocations": 1,
                "elapsed_seconds": time.monotonic() - started,
                "exception": ollama.sanitized_exception(error), "worker_cessation": "UNKNOWN"}, 8192)
            raise

    def generate(self, actor, source, *, on_post=None):
        self.validate(actor)
        if (sha(source.encode("utf-8")) != SOURCE_SHA256 or
                sha(ollama.INSTRUCTION.encode("utf-8")) != INSTRUCTION_SHA or
                sha((ollama.INSTRUCTION + source).encode("utf-8")) != PROMPT_SHA):
            raise Blocked("Registered prompt/source identity changed; no calls.")
        self.reserve("preflight-started", authorization_sha256=self.authorization_sha256)
        self.active = True
        try:
            if self.paths.profile.enhanced_capture:
                self.paths.check(self.paths.releases / (self.paths.profile.prefix + ".http-evidence")).mkdir(exist_ok=False)
            self.reserve("version-claimed")
            version, _ = self.exchange("GET", "/api/version", timeout=10)
            if version.get("version") != VERSION:
                raise ollama.TransportError("Version mismatch.", code="VERSION_MISMATCH")
            self.reserve("tags-claimed")
            tags, _ = self.exchange("GET", "/api/tags", timeout=10)
            models = tags.get("models", [])
            targets = [m for m in models if isinstance(m, dict) and
                       (m.get("name") == MODEL or m.get("model") == MODEL)]
            if len(targets) != 1 or targets[0].get("digest") != DIGEST:
                raise ollama.TransportError("Model identity mismatch.", code="MODEL_DIGEST_MISMATCH")
            observations = {"version": VERSION, "model": MODEL, "digest": DIGEST,
                            "requested_options": dict(OPTIONS), "effective_settings": "UNKNOWN"}
            self.reserve("generation-claimed", authorization_sha256=self.authorization_sha256)
            capture = self.paths.check(self.paths.summary / "response-evidence")
            capture.mkdir(exist_ok=False)
            self.write(capture / "preflight.json", observations)
            self.calls["generation_admissions"] += 1
            payload = {"model": MODEL, "prompt": ollama.INSTRUCTION + source,
                       "stream": False, "keep_alive": "5m", "options": dict(OPTIONS)}
            if sha(json.dumps(payload).encode("utf-8")) != PAYLOAD_SHA:
                raise Blocked("Payload identity changed; release consumed.")

            def raw_capture(raw, metadata):
                self.last_response = {"transport": metadata}
                ollama.evidence_write(capture / "response.bin", raw, 131072, "EVIDENCE_RAW_WRITE_FAILED")
                self.write(capture / "transport.json", metadata, 4096)

            response, transport = self.exchange("POST", "/api/generate", payload, timeout=1200,
                                                on_invocation=on_post,
                                                capture=raw_capture)
            fields = {key: {"present": key in response, "type": type(response.get(key)).__name__,
                            "value": response.get(key) if isinstance(response.get(key), str) else None}
                      for key in ("response", "thinking")}
            self.write(capture / "fields.json", fields, 135168)
            usage = {key: response.get(key, "UNKNOWN") for key in
                     ("total_duration", "load_duration", "prompt_eval_count", "prompt_eval_duration",
                      "eval_count", "eval_duration")}
            usage = {k: v if type(v) in (int, float) and 0 <= v < 2**63 else "UNKNOWN"
                     for k, v in usage.items()}
            self.last_response = {"transport": transport, "observed_preflight": observations,
                                  "model": MODEL if response.get("model") == MODEL else "UNEXPECTED_MODEL",
                                  "done": response.get("done") is True, "usage": usage,
                                  "worker_cessation": "UNKNOWN"}
            self.write(capture / "completion.json", self.last_response)
            if response.get("model") != MODEL:
                raise ollama.TransportError("Model mismatch.", code="RESPONSE_MODEL_MISMATCH")
            if response.get("done") is not True:
                raise ollama.TransportError("Incomplete generation.", code="GENERATION_INCOMPLETE")
            if response.get("error"):
                raise ollama.TransportError("Server error.", code="SERVER_ERROR_PRESENT")
            if "response" not in response:
                raise ollama.TransportError("Final response missing.", code="FINAL_RESPONSE_MISSING")
            self.reserve("closed", status="response_received", calls=self.calls)
            return response["response"], self.last_response
        except Exception as error:
            code = getattr(error, "code", "TRANSPORT_TIMEOUT" if isinstance(error, TimeoutError) else "LOCAL_IO_FAILED")
            if not self.paths.claim("closed").exists():
                try:
                    self.reserve("closed", status="unresolved", reason_code=code,
                                 calls=self.calls, worker_cessation="UNKNOWN")
                except Exception:
                    pass  # Original claims/raw evidence remain; never retry a failed capture.
            raise
        finally:
            self.active = False
