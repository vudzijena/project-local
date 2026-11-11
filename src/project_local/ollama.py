"""Fixed loopback Ollama transport: no proxy, redirect, fallback or retry.

The deadline timer closes only this client's socket, not the shared model worker.
It never starts a second request. Closing HTTP cannot establish worker cessation.
"""

import hashlib
import http.client
import json
import socket
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from .client import MODEL, SETTINGS

HOST, PORT = "127.0.0.1", 11434
EXPECTED_VERSION = "0.40.4"
EXPECTED_DIGEST = "359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"
BODY_LIMIT = 131072
PROMPT_VERSION = "five-fact-markdown-v1"
RELEASE_INTENT = Path(__file__).resolve().parents[2] / ".local/project-local/increment-1/live-release-2026-10-26.intent.json"
LEGACY_RELEASE_ID = "increment-1-live-2026-10-26"
DIAGNOSTIC_RELEASE_ID = "increment-1-diagnostic-2026-10-28-01"
DIAGNOSTIC_STATE = RELEASE_INTENT.parent / "live-diagnostic-2026-10-28-01"
DIAGNOSTIC_INTENT = RELEASE_INTENT.parent / "live-diagnostic-2026-10-28-01.intent.json"
TOKEN_DIAGNOSTIC_RELEASE_ID = "increment-1-diagnostic-2026-10-28-02"
TOKEN_DIAGNOSTIC_STATE = RELEASE_INTENT.parent / "live-diagnostic-2026-10-28-02"
TOKEN_DIAGNOSTIC_INTENT = RELEASE_INTENT.parent / "live-diagnostic-2026-10-28-02.intent.json"
QWEN25_RELEASE_ID = "increment-1-qwen25-2026-10-29-01"
QWEN25_STATE = RELEASE_INTENT.parent / "live-qwen25-2026-10-29-01"
QWEN25_INTENT = RELEASE_INTENT.parent / "live-qwen25-2026-10-29-01.intent.json"
QWEN25_MODEL = "qwen2.5:3b-instruct-q4_K_M"
QWEN25_DIGEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"
INSTRUCTION = (
    "Summarize the fictional meeting below as concise Markdown bullets. "
    "Include the approved budget and person, invitation owner and deadline, "
    "venue decision, booking responsibility, and next meeting date. "
    "Use only the source facts; preserve undecided and unassigned items. "
    "Return only the useful summary.\n\nFICTIONAL SOURCE:\n"
)


class TransportError(Exception):
    def __init__(self, message, code="TRANSPORT_REJECTED"):
        super().__init__(message)
        self.code = code


class CaptureError(TransportError):
    """Fixed reason codes only; underlying OS/server text is never exposed."""


def release_selection(release_id=None):
    """Fixed human-authorized identities; legacy stays the default."""
    if release_id is None or release_id == LEGACY_RELEASE_ID:
        return LEGACY_RELEASE_ID, RELEASE_INTENT, None
    if release_id == DIAGNOSTIC_RELEASE_ID:
        return DIAGNOSTIC_RELEASE_ID, DIAGNOSTIC_INTENT, DIAGNOSTIC_STATE
    if release_id == TOKEN_DIAGNOSTIC_RELEASE_ID:
        return TOKEN_DIAGNOSTIC_RELEASE_ID, TOKEN_DIAGNOSTIC_INTENT, TOKEN_DIAGNOSTIC_STATE
    if release_id == QWEN25_RELEASE_ID:
        return QWEN25_RELEASE_ID, QWEN25_INTENT, QWEN25_STATE
    raise TransportError("Release identity is not authorized.", code="RELEASE_ID_REJECTED")


def release_options(release_id=None):
    selected, _, _ = release_selection(release_id)
    result = dict(SETTINGS)  # Historical/substitute defaults remain untouched.
    if selected == TOKEN_DIAGNOSTIC_RELEASE_ID:
        result["num_predict"] = 2048
    return result


def release_model(release_id=None):
    selected, _, _ = release_selection(release_id)
    return (QWEN25_MODEL, QWEN25_DIGEST) if selected == QWEN25_RELEASE_ID else (MODEL, EXPECTED_DIGEST)


def release_provenance(release_id):
    """Pure identity data, shared with offline lifecycle; no client or request."""
    selected, _, _ = release_selection(release_id)
    model, model_digest = release_model(selected)
    return {"release_id": selected, "requested_options": release_options(selected),
            "endpoint": "http://127.0.0.1:11434", "model": model, "model_digest": model_digest,
            "ollama_version": EXPECTED_VERSION, "prompt_version": PROMPT_VERSION,
            "instruction_sha256": hashlib.sha256(INSTRUCTION.encode()).hexdigest(),
            "stream": False, "keep_alive": "5m", "deadline_seconds": 1200}


def evidence_write(path, data, limit, code):
    if len(data) > limit:
        raise CaptureError("Bounded evidence capture failed.", code="EVIDENCE_SIZE_LIMIT")
    try:
        with path.open("xb") as stream:
            stream.write(data)
            stream.flush()
            __import__("os").fsync(stream.fileno())
    except (OSError, ValueError):
        raise CaptureError("Evidence write failed; no retry.", code=code) from None


def remaining(deadline):
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise TimeoutError("Total client deadline exceeded; no retry.")
    return seconds


def sanitized_exception(error, *, max_nodes=4):
    """Bounded class/OS-code graph only. Never stringify exceptions or attributes."""
    if not 1 <= max_nodes <= 4:
        raise ValueError("Exception graph limit must be between one and four.")
    pending, indexes, nodes = [error], {id(error): 0}, []
    truncated = False

    def attr(value, name):
        try:
            return getattr(value, name, None)
        except Exception:
            return None

    while len(nodes) < len(pending):
        item = pending[len(nodes)]
        name = type(item).__name__
        if not name or len(name) > 64 or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in name):
            name = "Exception"
        node = {"class": name}
        for field in ("errno", "winerror"):
            number = attr(item, field)
            node[field] = number if type(number) is int and -(2**63) < number < 2**63 else None
        for field in ("cause", "context"):
            other = attr(item, "__" + field + "__")
            if not isinstance(other, BaseException):
                node[field] = None
            elif id(other) in indexes:
                node[field] = indexes[id(other)]
            elif len(pending) < max_nodes:
                node[field] = len(pending)
                indexes[id(other)] = len(pending)
                pending.append(other)
            else:
                node[field] = None
                truncated = True
        nodes.append(node)

    colors = {}
    def cycle(index):
        if colors.get(index) == 1:
            return True
        if colors.get(index) == 2:
            return False
        colors[index] = 1
        for field in ("cause", "context"):
            target = nodes[index][field]
            if target is not None and cycle(target):
                return True
        colors[index] = 2
        return False
    return {"nodes": nodes, "chain_truncated": truncated, "cycle_detected": cycle(0)}


def _diagnostic_exchange(timeout, diagnostic):
    """Optional one-version-GET capture; normal exchange behavior stays separate."""
    started = time.monotonic()
    deadline = started + timeout
    connection = timer = watchdog_socket = None
    expired = threading.Event()
    chunks, size = [], 0
    status = length = None
    eof, truncated, captured = False, False, False
    phase = "connection_create"

    def emit(event, value):
        try:
            diagnostic(event, value)
        except Exception:
            raise CaptureError("Diagnostic capture failed; no retry.", code="DIAGNOSTIC_CAPTURE_FAILED") from None

    def metadata():
        raw = b"".join(chunks)[:BODY_LIMIT]
        valid_length = length is None or (isinstance(length, str) and length.isdecimal()
                                          and len(length) <= 20 and int(length) == len(raw))
        return {"phase": phase, "elapsed_seconds": time.monotonic() - started,
                "network_deadline_seconds": timeout,
                "deadline_expired": expired.is_set() or time.monotonic() >= deadline,
                "http_status": status, "response_bytes": len(raw) if status is not None else None,
                "response_sha256": hashlib.sha256(raw).hexdigest() if status is not None else None,
                "body_complete": bool(eof and valid_length and not truncated),
                "eof_observed": eof, "truncated_to_bound": truncated}

    def preserve():
        nonlocal captured
        if status is not None and not captured:
            captured = True  # Never retry a partially failed file capture.
            emit("response", {"raw": b"".join(chunks)[:BODY_LIMIT], "metadata": metadata()})

    def interrupt():
        expired.set()
        if watchdog_socket is not None:
            try:
                watchdog_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                watchdog_socket.close()
            except OSError:
                pass

    try:
        try:
            connection = http.client.HTTPConnection(HOST, PORT, timeout=remaining(deadline))
            timer = threading.Timer(remaining(deadline), interrupt)
            timer.daemon = True
            timer.start()
            phase = "connect"
            connection.connect()
            watchdog_socket = connection.sock.dup()
            if expired.is_set():
                raise TimeoutError("Diagnostic deadline exceeded.")
            connection.sock.settimeout(remaining(deadline))
            phase = "request"
            connection.request("GET", "/api/version", body=None,
                               headers={"Content-Type": "application/json", "Accept": "application/json",
                                        "Accept-Encoding": "identity"})
            phase = "response_headers"
            response = connection.getresponse()
            status = response.status if type(response.status) is int else None
            remaining(deadline)
            length = response.getheader("Content-Length")
            encoding = response.getheader("Content-Encoding", "identity")
            phase = "response_body"
            while size <= BODY_LIMIT:
                remaining(deadline)
                chunk = response.read1(min(8192, BODY_LIMIT + 1 - size))
                if not chunk:
                    eof = True
                    break
                if not isinstance(chunk, bytes):
                    raise TypeError("Response bytes required.")
                take = min(len(chunk), BODY_LIMIT + 1 - size)
                chunks.append(chunk[:take])
                size += take
                if size > BODY_LIMIT:
                    truncated = True
                    break
            remaining(deadline)
            if expired.is_set():
                raise TimeoutError("Diagnostic deadline exceeded.")
            # Persist bounded bytes before either status or JSON validation.
            preserve()
            phase = "status_validation"
            if status != 200:
                raise TransportError("Non-200 response; no retry.", code="HTTP_STATUS_REJECTED")
            if encoding != "identity":
                raise TransportError("Encoded response prohibited.", code="RESPONSE_ENCODING_UNSUPPORTED")
            if length is not None and (not isinstance(length, str) or not length.isdecimal() or len(length) > 20):
                raise TransportError("Invalid response length.", code="RESPONSE_LENGTH_INVALID")
            if truncated or (length is not None and int(length) > BODY_LIMIT):
                raise TransportError("Response exceeds bound.", code="RESPONSE_TOO_LARGE")
            raw = b"".join(chunks)
            if length is not None and len(raw) != int(length):
                raise TransportError("Incomplete response.", code="RESPONSE_INCOMPLETE")
            phase = "json_validation"
            try:
                result = json.loads(raw)
            except (ValueError, UnicodeError, RecursionError):
                raise TransportError("Malformed JSON response.", code="RESPONSE_JSON_INVALID") from None
            if not isinstance(result, dict):
                raise TransportError("Expected JSON object.", code="RESPONSE_NOT_OBJECT")
            return result, metadata()
        finally:
            if timer is not None:
                timer.cancel()
            if connection is not None:
                connection.close()
            if timer is not None:
                timer.join()
            if watchdog_socket is not None:
                watchdog_socket.close()
    except Exception as error:
        preserve()
        if not isinstance(error, CaptureError):
            value = dict(metadata(), exception=sanitized_exception(error))
            if len(json.dumps(value).encode("utf-8")) > 8192:
                raise CaptureError("Diagnostic metadata exceeds bound.", code="EVIDENCE_SIZE_LIMIT") from None
            emit("exception", value)
        raise


def exchange(method, path, payload=None, *, timeout=10, capture=None, diagnostic=None):
    """Exactly one bounded HTTP request, without environment/proxy discovery."""
    if (method, path) not in {("GET", "/api/version"), ("GET", "/api/tags"),
                              ("GET", "/api/ps"), ("POST", "/api/generate")}:
        raise TransportError("Route is not allowlisted.")
    if not 0 < timeout <= (1200 if method == "POST" else 10):
        raise TransportError("Invalid deadline.")
    if (method == "GET" and payload is not None) or (method == "POST" and not isinstance(payload, dict)):
        raise TransportError("Invalid request payload.")
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    if body is not None and len(body) > BODY_LIMIT:
        raise TransportError("Request body exceeds bound.")
    if diagnostic is not None:
        if ((method, path) != ("GET", "/api/version") or timeout != 10 or capture is not None
                or not callable(diagnostic)):
            raise TransportError("Diagnostic is restricted to one version GET.")
        return _diagnostic_exchange(timeout, diagnostic)
    started = time.monotonic()
    deadline = started + timeout
    connection = http.client.HTTPConnection(HOST, PORT, timeout=remaining(deadline))
    expired = threading.Event()
    watchdog_socket = [None]

    def interrupt():
        expired.set()
        sock = watchdog_socket[0]
        if sock is not None:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            sock.close()

    timer = threading.Timer(remaining(deadline), interrupt)
    timer.daemon = True
    timer.start()
    chunks, size, captured = [], 0, False
    status = None

    def preserve(complete, truncated=False):
        nonlocal captured
        if capture is not None and not captured:
            captured = True  # Never overwrite/retry a partially failed capture.
            raw = b"".join(chunks)[:BODY_LIMIT]
            capture(raw, {"elapsed_seconds": time.monotonic() - started,
                          "response_bytes": len(raw),
                          "response_sha256": hashlib.sha256(raw).hexdigest(),
                          "http_status": status, "body_complete": complete,
                          "truncated_to_bound": truncated})
    try:
        connection.connect()
        # A duplicate retains shutdown access even if getresponse() detaches a
        # Connection: close socket into its response file object.
        watchdog_socket[0] = connection.sock.dup()
        if expired.is_set():
            raise TimeoutError("Deadline expired while connecting.")
        connection.sock.settimeout(remaining(deadline))
        connection.request(method, path, body=body, headers={"Content-Type": "application/json",
                                                           "Accept": "application/json",
                                                           "Accept-Encoding": "identity"})
        response = connection.getresponse()
        status = response.status
        remaining(deadline)
        if response.status != 200:
            raise TransportError("Non-200 response; redirects/fallback/retry prohibited.", code="HTTP_STATUS_REJECTED")
        if response.getheader("Content-Encoding", "identity") != "identity":
            raise TransportError("Encoded response prohibited.", code="RESPONSE_ENCODING_UNSUPPORTED")
        length = response.getheader("Content-Length")
        if length is not None and not length.isdecimal():
            raise TransportError("Invalid response length.", code="RESPONSE_LENGTH_INVALID")
        if length is not None and int(length) > BODY_LIMIT:
            raise TransportError("Response size exceeds bound.", code="RESPONSE_TOO_LARGE")
        while True:
            remaining(deadline)
            chunk = response.read1(min(8192, BODY_LIMIT + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
            if size > BODY_LIMIT:
                preserve(False, truncated=True)
                raise TransportError("Response exceeds body bound.", code="RESPONSE_TOO_LARGE")
        remaining(deadline)
        if expired.is_set():
            raise TimeoutError("Total client deadline exceeded; worker cessation UNKNOWN.")
        raw = b"".join(chunks)
        # Preserve bounded bytes before length, JSON, field or artifact validation.
        preserve(length is None or len(raw) == int(length))
        if length is not None and len(raw) != int(length):
            raise TransportError("Incomplete response; no retry.", code="RESPONSE_INCOMPLETE")
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError, RecursionError):
            raise TransportError("Malformed JSON response; no retry.", code="RESPONSE_JSON_INVALID") from None
        if not isinstance(result, dict):
            raise TransportError("Expected JSON object.", code="RESPONSE_NOT_OBJECT")
        return result, {"elapsed_seconds": time.monotonic() - started,
                        "response_bytes": len(raw), "response_sha256": hashlib.sha256(raw).hexdigest()}
    except Exception as error:
        if not captured and status is not None:
            preserve(False)
        if isinstance(error, CaptureError):
            raise
        if expired.is_set():
            raise TimeoutError("Total client deadline exceeded; worker cessation UNKNOWN.") from error
        raise
    finally:
        timer.cancel()
        connection.close()
        timer.join()
        if watchdog_socket[0] is not None:
            watchdog_socket[0].close()


def preflight(release_id=None):
    """Three GETs only; select/report target model metadata, not unrelated state."""
    requested = release_options(release_id)
    model, expected_digest = release_model(release_id)
    version, _ = exchange("GET", "/api/version")
    if version.get("version") != EXPECTED_VERSION:
        raise TransportError("Ollama version mismatch: expected " + EXPECTED_VERSION +
                             "; observed " + str(version.get("version")))
    tags, _ = exchange("GET", "/api/tags")
    targets = [m for m in tags.get("models", []) if m.get("name") == model or m.get("model") == model]
    if len(targets) != 1 or targets[0].get("digest") != expected_digest:
        raise TransportError("Required installed model/digest unavailable or mismatched.")
    running, _ = exchange("GET", "/api/ps")
    loaded = [m for m in running.get("models", []) if m.get("name") == model or m.get("model") == model]
    if len(loaded) > 1:
        raise TransportError("Ambiguous loaded-model metadata.")
    observed = {key: loaded[0].get(key, "UNKNOWN") for key in
                ("digest", "size_vram", "context_length")} if loaded else {"loaded": False}
    if loaded:
        if observed["digest"] not in (expected_digest, "UNKNOWN"):
            raise TransportError("Loaded model digest mismatch.")
        if observed["size_vram"] not in (0, "UNKNOWN"):
            raise TransportError("Loaded processor metadata is incompatible with CPU-only request.")
        if observed["context_length"] not in (4096, "UNKNOWN"):
            raise TransportError("Loaded context metadata mismatch.")
    return {"version": version["version"], "model": model, "digest": expected_digest,
            "loaded_target_metadata": observed,
            "requested_settings": requested, "stream": False, "keep_alive": "5m",
            "effective_temperature_output_limit": "UNKNOWN (not exposed by metadata GETs)"}


class OllamaClient:
    name = "live-ollama-loopback-v1"
    deadline_seconds = 1200

    def __init__(self, observations, release_id=None):
        self.release_id, self.intent_path, self.required_state = release_selection(release_id)
        self.model_name, self.model_digest = release_model(self.release_id)
        if (observations.get("version") != EXPECTED_VERSION or
                observations.get("digest") != self.model_digest or
                observations.get("model") != self.model_name):
            raise TransportError("Passing preflight observations required.")
        self.observations = observations
        self.attempted = False
        self.last_response = None
        self.claimed = False
        self.capture_dir = None

    def request_options(self):
        return release_options(self.release_id)

    def request_model(self):
        return self.model_name

    def claim_attempt(self, request_id, source_sha256, work):
        # Exclusive creation is the release-wide fence across fresh directories.
        # Never clear this marker after failure, timeout, crash or success.
        if self.required_state is not None and Path(work).resolve() != self.required_state.resolve():
            raise TransportError("Release requires its exact isolated state.", code="RELEASE_STATE_MISMATCH")
        record = {"release_id": self.release_id, "request_id": request_id, "source_sha256": source_sha256,
                  "state_directory": str(Path(work).resolve()),
                  "claimed_at": datetime.now(timezone.utc).isoformat(),
                  "model": self.model_name, "model_digest": self.model_digest, "attempt_limit": 1}
        with self.intent_path.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, indent=2)
            stream.flush()
            __import__("os").fsync(stream.fileno())
        self.capture_dir = Path(work).resolve() / "response-evidence"
        allowed = Path(__file__).resolve().parents[2] / ".local/project-local/increment-1"
        if not self.capture_dir.is_relative_to(allowed.resolve()):
            raise CaptureError("Evidence directory outside working boundary.", code="EVIDENCE_PATH_INVALID")
        try:
            self.capture_dir.mkdir(exist_ok=False)
        except OSError:
            raise CaptureError("Evidence directory unavailable.", code="EVIDENCE_SETUP_FAILED") from None
        self.claimed = True

    def capture_raw(self, raw, transport):
        self.last_response = {"transport": transport, "observed_preflight": self.observations}
        if self.capture_dir is None:
            raise CaptureError("Evidence directory unavailable.", code="EVIDENCE_SETUP_FAILED")
        evidence_write(self.capture_dir / "response.bin", raw, BODY_LIMIT, "EVIDENCE_RAW_WRITE_FAILED")
        evidence_write(self.capture_dir / "transport.json", json.dumps(transport).encode(),
                       4096, "EVIDENCE_METADATA_WRITE_FAILED")

    def capture_fields(self, result):
        def field(name):
            value = result.get(name)
            return {"present": name in result, "type": type(value).__name__,
                    "value": value if isinstance(value, str) else None}
        fields = {"response": field("response"), "thinking": field("thinking")}
        # These content-bearing fields stay in ignored evidence, never normal errors.
        evidence_write(self.capture_dir / "fields.json", json.dumps(fields).encode(),
                       BODY_LIMIT + 4096, "EVIDENCE_FIELDS_WRITE_FAILED")

    def record_validation(self, code):
        # The caller supplies only stable internal codes, never server content.
        if self.capture_dir is None or self.last_response is None:
            return
        if not code or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ_" for c in code):
            raise CaptureError("Invalid diagnostic code.", code="EVIDENCE_CODE_INVALID")
        evidence_write(self.capture_dir / ("validation-" + code + ".json"),
                       json.dumps({"reason_code": code, "approved": False}).encode(),
                       4096, "EVIDENCE_VALIDATION_WRITE_FAILED")

    def provenance(self):
        return release_provenance(self.release_id)

    def summarize(self, source):
        if not self.claimed:
            raise TransportError("Durable release attempt claim required before dispatch.")
        if self.attempted:
            raise TransportError("One attempt only; no retry.")
        self.attempted = True
        result, transport = exchange("POST", "/api/generate", {
            "model": self.model_name, "prompt": INSTRUCTION + source, "stream": False,
            "keep_alive": "5m", "options": self.request_options()}, timeout=1200,
            capture=self.capture_raw)
        def number(key):
            value = result.get(key)
            return value if type(value) in (int, float) and 0 <= value < 2**63 else "UNKNOWN"
        self.last_response = {"transport": transport, "observed_preflight": self.observations,
                              "model": self.model_name if result.get("model") == self.model_name else "UNEXPECTED_MODEL",
                              "done": result.get("done") is True,
                              "done_reason": result.get("done_reason") if result.get("done_reason") in ("stop", "length") else "UNKNOWN",
                              **{k: number(k) for k in
                                 ("total_duration", "load_duration", "prompt_eval_count",
                                  "prompt_eval_duration", "eval_count", "eval_duration")}}
        self.last_response["fields"] = {key: {"present": key in result,
            "type": type(result.get(key)).__name__,
            "characters": len(result[key]) if isinstance(result.get(key), str) else None}
            for key in ("response", "thinking")}
        self.capture_fields(result)
        evidence_write(self.capture_dir / "completion.json", json.dumps(self.last_response).encode(),
                       16384, "EVIDENCE_METADATA_WRITE_FAILED")
        if result.get("model") != self.model_name:
            raise TransportError("Generation model mismatch.", code="RESPONSE_MODEL_MISMATCH")
        if result.get("done") is not True:
            raise TransportError("Incomplete generation response.", code="GENERATION_INCOMPLETE")
        if result.get("error"):
            raise TransportError("Server reported an error.", code="SERVER_ERROR_PRESENT")
        if "response" not in result:
            raise TransportError("Final response field missing.", code="FINAL_RESPONSE_MISSING")
        return {"text": result.get("response"), "usage": self.last_response}
