"""One operator, fixed fictional profiles, fixed fixture and summary processor.

Profiles are selected by the trusted operator, not authentication. No request
payload is accepted and model text is never interpreted as authority or commands.
"""

import hashlib
import json
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .client import MODEL, SETTINGS

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "fixtures/synthetic/alice-meeting-v1.txt"
WORK = ROOT / ".local/project-local/increment-1"
POLICY = "fictional-alice-only-v1"
PROCESSOR = "meeting-summary-v1"
SOURCE_VERSION = "ALICE-MEETING-V1"
SOURCE_SHA256 = "ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708"
PURPOSE = "meeting-summary-review"
MAX_BYTES = 65536


class Blocked(Exception):
    def __init__(self, message, code="REQUEST_BLOCKED"):
        super().__init__(message)
        self.code = code


def digest(data):
    return hashlib.sha256(data).hexdigest()


def utcnow():
    return datetime.now(timezone.utc)


def expiry(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if result.tzinfo is None:
            raise ValueError()
        return result.astimezone(timezone.utc)
    except (ValueError, TypeError):
        raise Blocked("Expiry must be an ISO timestamp with timezone.") from None


class App:
    def __init__(self, work=WORK, source=SOURCE, client=None, clock=utcnow, *, existing=False, readonly=False):
        self.work = Path(work)
        self.source = Path(source)
        self.client = client
        self.clock = clock
        self.reads = []  # process-local test instrumentation, never content
        self.deadline = time.monotonic() + 10
        if readonly and not existing:
            raise Blocked("Read-only lifecycle requires existing state.")
        if existing:
            mode = "ro" if readonly else "rw"
            self.db = sqlite3.connect((self.work.resolve() / "state.sqlite3").as_uri() + "?mode=" + mode,
                                      uri=True, timeout=10)
        else:
            self.work.mkdir(parents=True, exist_ok=True)
            self.db = sqlite3.connect(self.work / "state.sqlite3", timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.set_progress_handler(
            lambda: int(time.monotonic() > self.deadline), 100
        )
        if existing:
            return  # No schema setup, directory creation or restart-state mutation.
        self.db.execute("""CREATE TABLE IF NOT EXISTS requests (
            id TEXT PRIMARY KEY, actor TEXT, status TEXT, binding TEXT,
            approval TEXT, dispatches INTEGER DEFAULT 0,
            responses INTEGER DEFAULT 0, usage TEXT DEFAULT 'UNKNOWN',
            waiting REAL DEFAULT 0, error TEXT)""")
        self.db.execute("UPDATE requests SET status='unresolved', "
                        "error='Interrupted attempt; worker cessation UNKNOWN' "
                        "WHERE status='in_flight'")
        self.db.commit()

    def close(self):
        self.db.close()

    def permission(self, actor):
        # Denial must happen before source/artifact reads and dispatch.
        if actor != "alice":
            raise Blocked("Denied: missing or unauthorized fictional profile.")

    def metadata(self):
        self.deadline = time.monotonic() + 10

    def read(self, path):
        self.reads.append(str(path))
        with Path(path).open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise Blocked("Artifact/source exceeds the bounded input size.")
        return data

    def row(self, actor, request_id):
        self.permission(actor)
        self.metadata()
        row = self.db.execute("SELECT * FROM requests WHERE id=? AND actor=?",
                              (request_id, actor)).fetchone()
        if row is None:
            raise Blocked("Unknown request.")
        return row

    def artifact(self, request_id):
        # IDs are obtained only from the state store, never used as caller paths.
        return self.work / (str(uuid.UUID(request_id)) + ".v1.md")

    def binding(self, actor, source):
        result = {"actor": actor, "scope": "alice-only", "purpose": PURPOSE,
                "source_sha256": digest(source), "source_version": SOURCE_VERSION,
                "policy_version": POLICY, "processor_version": PROCESSOR,
                "artifact_version": 1, "model": MODEL, "settings": SETTINGS,
                "client": getattr(self.client, "name", "disabled")}
        if hasattr(self.client, "provenance"):
            result["transport"] = self.client.provenance()
        if hasattr(self.client, "request_options"):
            result["settings"] = self.client.request_options()
        if hasattr(self.client, "request_model"):
            result["model"] = self.client.request_model()
        return result

    def request(self, actor, kind="summary"):
        self.permission(actor)
        if kind != "summary":
            raise Blocked("Unknown request kind.")
        self.metadata()
        live = getattr(self.client, "name", "").startswith("live-ollama-")
        if live:
            resolved = self.work.resolve()
            if not resolved.is_relative_to(WORK.resolve()) or not resolved.name.startswith("live-"):
                raise Blocked("Live requests require a separate live-* directory under increment-1 state.")
            if self.source.resolve() != SOURCE.resolve():
                raise Blocked("Live route is restricted to the unchanged fictional meeting fixture.")
            other = self.db.execute("SELECT binding FROM requests").fetchall()
            if any(json.loads(item[0]).get("client") != self.client.name for item in other):
                raise Blocked("Mixed substitute/live state is prohibited.")
        prior = self.db.execute("SELECT * FROM requests WHERE actor=? ORDER BY rowid DESC LIMIT 1",
                                (actor,)).fetchone()
        if prior is not None:
            return self.repeat(actor, prior["id"])
        if self.client is None:
            raise Blocked("Live generation is disabled; choose the substitute walkthrough.")
        source = self.read(self.source)
        if live and digest(source) != SOURCE_SHA256:
            raise Blocked("Fictional fixture identity changed; no dispatch.")
        source.decode("utf-8")
        binding = self.binding(actor, source)
        request_id = str(uuid.uuid4())
        self.db.execute("INSERT INTO requests(id,actor,status,binding) VALUES(?,?,?,?)",
                        (request_id, actor, "in_flight", json.dumps(binding, sort_keys=True)))
        self.db.commit()
        started = time.monotonic()
        try:
            if live:
                self.client.claim_attempt(request_id, binding["source_sha256"], self.work)
            self.db.execute("UPDATE requests SET dispatches=1 WHERE id=?", (request_id,))
            self.db.commit()
            model_started = time.monotonic()
            response = self.client.summarize(source.decode("utf-8"))
            waiting = time.monotonic() - model_started
            self.metadata()
            self.db.execute("UPDATE requests SET responses=1,waiting=? WHERE id=?",
                            (waiting, request_id))
            self.db.commit()
            if waiting > getattr(self.client, "deadline_seconds", 60):
                raise Blocked("Client operation exceeded its deadline; no retry.", code="CLIENT_DEADLINE")
            if "text" not in response:
                raise Blocked("Final summary missing.", code="FINAL_RESPONSE_MISSING")
            text = response["text"]
            if not isinstance(text, str):
                raise Blocked("Invalid summary type.", code="FINAL_RESPONSE_NOT_TEXT")
            if not text.strip():
                raise Blocked("Empty final summary.", code="FINAL_RESPONSE_EMPTY")
            if "\x00" in text:
                raise Blocked("Invalid summary text.", code="FINAL_RESPONSE_NUL")
            provenance = json.dumps(binding, sort_keys=True)
            artifact = (text + "\n\n## Provenance\n\nSource: "
                        "fixtures/synthetic/alice-meeting-v1.txt\n\n"
                        + provenance + "\n").encode("utf-8")
            if live:
                artifact += ("\n## Observed response metadata\n\n" +
                             json.dumps(response.get("usage"), sort_keys=True) + "\n").encode("utf-8")
            if len(artifact) > MAX_BYTES:
                raise Blocked("Generated artifact exceeds size bound.", code="ARTIFACT_TOO_LARGE")
            with self.artifact(request_id).open("xb") as stream:
                stream.write(artifact)
            if live:
                self.client.record_validation("DRAFT_VALIDATED")
            self.db.execute("UPDATE requests SET status='draft',usage=? WHERE id=?",
                            (json.dumps(response.get("usage")) if response.get("usage") is not None
                             else "UNKNOWN", request_id))
            self.db.commit()
            return {"id": request_id, "status": "draft", "approved": False}
        except Exception as error:
            self.metadata()
            code = getattr(error, "code", None)
            if code is None:
                code = ("TRANSPORT_TIMEOUT" if isinstance(error, TimeoutError) else
                        "ARTIFACT_ENCODING_INVALID" if isinstance(error, UnicodeError) else
                        "LOCAL_IO_FAILED" if isinstance(error, OSError) else "UNEXPECTED_FAILURE")
            capture_code = None
            if live:
                try:
                    self.client.record_validation(code)
                except Exception as capture_error:
                    capture_code = getattr(capture_error, "code", "EVIDENCE_VALIDATION_WRITE_FAILED")
            if live and self.client.last_response is not None:
                self.db.execute("UPDATE requests SET responses=1,usage=? WHERE id=?",
                                (json.dumps(self.client.last_response), request_id))
            self.db.execute("UPDATE requests SET status='unresolved',waiting=?,error=? WHERE id=?",
                            (time.monotonic() - started, json.dumps({"reason_code": code,
                             "capture_failure_code": capture_code, "error_type": type(error).__name__,
                             "retry": False, "worker_cessation": "UNKNOWN"}), request_id))
            self.db.commit()
            raise Blocked("Attempt unresolved: " + code + "; no retry.", code=code) from None

    def review(self, actor, request_id):
        row = self.row(actor, request_id)
        if row["status"] not in ("draft", "approved"):
            raise Blocked("No reviewable artifact.")
        source = self.read(self.source)
        artifact = self.read(self.artifact(row["id"]))
        return {"id": request_id, "status": row["status"],
                "source": source.decode("utf-8"), "draft": artifact.decode("utf-8"),
                "source_sha256": digest(source), "artifact_sha256": digest(artifact)}

    def approve(self, actor, request_id, source_sha, artifact_sha, expires, confirmation):
        row = self.row(actor, request_id)
        if row["status"] != "draft":
            raise Blocked("Only a draft can be explicitly approved.")
        if confirmation != "I reviewed and approve these exact bytes":
            raise Blocked("Explicit human review confirmation required.")
        until = expiry(expires)
        if until <= self.clock():
            raise Blocked("Approval must expire in the future.")
        source = self.read(self.source)
        artifact = self.read(self.artifact(row["id"]))
        binding = json.loads(row["binding"])
        if binding != self.binding(actor, source):
            raise Blocked("Source or processing context changed; review required.")
        if digest(source) != source_sha or digest(artifact) != artifact_sha:
            raise Blocked("Reviewed hashes do not match current bytes.")
        if not artifact.strip():
            raise Blocked("Empty artifact.")
        approval = dict(binding, artifact_sha256=artifact_sha, approver=actor,
                        approved_at=self.clock().isoformat(), expires=until.isoformat())
        self.db.execute("UPDATE requests SET status='approved',approval=? WHERE id=?",
                        (json.dumps(approval, sort_keys=True), request_id))
        self.db.commit()
        return {"id": request_id, "status": "approved"}

    def repeat(self, actor, request_id):
        row = self.row(actor, request_id)
        if row["status"] != "approved" or not row["approval"]:
            raise Blocked("Repeat blocked; explicit review/approval required, no regeneration.")
        approval = json.loads(row["approval"])
        if expiry(approval["expires"]) <= self.clock():
            raise Blocked("Approval expired; no regeneration.")
        source = self.read(self.source)
        binding = self.binding(actor, source)
        if any(approval.get(key) != value for key, value in binding.items()):
            raise Blocked("Reuse context invalidated; no regeneration.")
        artifact = self.read(self.artifact(row["id"]))
        if digest(artifact) != approval["artifact_sha256"]:
            raise Blocked("Artifact changed; no regeneration.")
        return {"id": request_id, "status": "reused", "artifact": artifact.decode("utf-8")}

    def revoke(self, actor, request_id):
        self.row(actor, request_id)
        self.db.execute("UPDATE requests SET status='revoked',approval=NULL WHERE id=?", (request_id,))
        self.db.commit()
        return {"id": request_id, "status": "revoked"}

    def status(self, actor, request_id):
        row = dict(self.row(actor, request_id))
        return {key: row[key] for key in ("id", "status", "dispatches", "responses",
                                         "usage", "waiting", "error")}
