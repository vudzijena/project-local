"""I13 summary storage and exact-result lifecycle, independent of I1 release gates."""

from contextlib import closing
import json
import time

from .app import App, Blocked, SOURCE, SOURCE_SHA256, SOURCE_VERSION, MAX_BYTES, digest
from .checkpoint import WriterLock
from .summary_release import Paths, TASK_ID, MODEL, OPTIONS, context


def permission(actor):
    App.permission(None, actor)


def final_bytes(text, binding, observed):
    if not isinstance(text, str):
        raise Blocked("Invalid final summary type.", code="FINAL_RESPONSE_NOT_TEXT")
    if not text.strip():
        raise Blocked("Empty final summary.", code="FINAL_RESPONSE_EMPTY")
    if "\0" in text:
        raise Blocked("Invalid final summary text.", code="FINAL_RESPONSE_NUL")
    # Only the response field is used; thinking is never a fallback for it.
    artifact = (text + "\n\n## Provenance\n\nSource: fixtures/synthetic/alice-meeting-v1.txt\n\n" +
                json.dumps(binding, sort_keys=True) + "\n\n## Observed response metadata\n\n" +
                json.dumps(observed, sort_keys=True) + "\n").encode("utf-8")
    if len(artifact) > MAX_BYTES:
        raise Blocked("Final artifact exceeds bound.", code="ARTIFACT_TOO_LARGE")
    return artifact


class SummaryApp(App):
    def __init__(self, paths, *, create=False, readonly=False):
        self.paths = paths
        work = paths.check(paths.summary)
        fresh = not (work / "state.sqlite3").exists()
        paths.check(work / "state.sqlite3")
        if fresh and (not create or readonly):
            raise Blocked("Existing I13 summary required; no automatic creation.")
        super().__init__(work, SOURCE, existing=not fresh, readonly=readonly)
        try:
            if self.db.execute("PRAGMA user_version").fetchone()[0] != 0:
                raise Blocked("Summary schema mismatch; no migration.")
            columns = tuple(row["name"] for row in self.db.execute("PRAGMA table_info(requests)"))
            if columns != ("id", "actor", "status", "binding", "approval", "dispatches",
                           "responses", "usage", "waiting", "error"):
                raise Blocked("Summary schema mismatch; no migration.")
        except Exception:
            self.close()
            raise

    def binding(self, actor, source):
        return {"actor": actor, "scope": "alice-only", "purpose": "meeting-summary-review",
                "task": "meeting-summary", "input_id": SOURCE_VERSION,
                "source_sha256": digest(source), "source_version": SOURCE_VERSION,
                "policy_version": "fictional-alice-only-v1", "processor_version": "meeting-summary-i13-v1",
                "artifact_version": 1, "model": MODEL, "settings": dict(OPTIONS),
                "client": "live-ollama-i13-v1", "transport": context(self.paths)}

    def row(self, actor, request_id):
        row = super().row(actor, request_id)
        expected = self.binding(actor, b"")
        expected["source_sha256"] = SOURCE_SHA256
        if row["id"] != self.paths.profile.task_id or json.loads(row["binding"]) != expected:
            raise Blocked("I13 summary context invalidated; no replacement.")
        if row["status"] != "approved" and row["approval"] is not None:
            raise Blocked("Conflicting summary approval state; review required.")
        return row

    def latest(self, actor):
        self.permission(actor)
        self.metadata()
        rows = self.db.execute("SELECT id,actor FROM requests LIMIT 2").fetchall()
        if len(rows) != 1 or rows[0]["actor"] != actor or rows[0]["id"] != self.paths.profile.task_id:
            raise Blocked("Ambiguous/orphaned I13 summary; no replacement.")
        return self.row(actor, self.paths.profile.task_id)

    def artifact(self, request_id):
        return self.paths.check(super().artifact(request_id))

    def status(self, actor, request_id):
        result = super().status(actor, request_id)
        row = self.row(actor, request_id)
        approval = json.loads(row["approval"]) if row["approval"] else None
        return dict(result, input_id=SOURCE_VERSION, task="meeting-summary",
                    calculations="unknown", provenance=json.loads(row["binding"]),
                    approved_artifact_sha256=approval["artifact_sha256"] if approval else None,
                    approval_expires=approval["expires"] if approval else None)

    def review(self, actor, request_id):
        result = super().review(actor, request_id)
        if result["source_sha256"] != SOURCE_SHA256:
            raise Blocked("Registered source changed; review blocked.")
        return dict(result, provenance=json.loads(self.row(actor, request_id)["binding"]))

    def new_request(self, actor, release):
        """New explicit gate; deliberately does NOT call legacy App.request."""
        self.permission(actor)
        if self.db.execute("SELECT 1 FROM requests LIMIT 1").fetchone() is not None:
            raise Blocked("Summary task already exists; no replacement.")
        source = self.read(SOURCE)
        if digest(source) != SOURCE_SHA256:
            raise Blocked("Registered meeting source changed; no calls.")
        source_text = source.decode("utf-8")
        binding = self.binding(actor, source)
        self.db.execute("INSERT INTO requests(id,actor,status,binding) VALUES(?,?,?,?)",
                        (self.paths.profile.task_id, actor, "in_flight", json.dumps(binding, sort_keys=True)))
        self.db.commit()
        started = time.monotonic()
        try:
            def record_post():
                self.metadata()
                self.db.execute("UPDATE requests SET dispatches=1 WHERE id=?", (self.paths.profile.task_id,))
                self.db.commit()  # Before possible HTTP effect; crash remains ambiguous, never retried.
            text, observed = release.generate(actor, source_text, on_post=record_post)
            self.metadata()
            data = final_bytes(text, binding, observed)
            with self.artifact(self.paths.profile.task_id).open("xb") as stream:
                stream.write(data)
                stream.flush()
                __import__("os").fsync(stream.fileno())
            release.write(self.paths.summary / "response-evidence/validation-DRAFT_VALIDATED.json",
                          {"reason_code": "DRAFT_VALIDATED", "approved": False})
            self.db.execute("UPDATE requests SET status='draft',dispatches=?,responses=1,usage=?,waiting=? WHERE id=?",
                            (release.calls["generation_post"], json.dumps(observed),
                             time.monotonic() - started, self.paths.profile.task_id))
            self.db.commit()
            return {"id": self.paths.profile.task_id, "status": "draft", "approved": False, "artifact_sha256": digest(data)}
        except Exception as error:
            self.metadata()
            code = getattr(error, "code", "TRANSPORT_TIMEOUT" if isinstance(error, TimeoutError)
                           else "ARTIFACT_ENCODING_INVALID" if isinstance(error, UnicodeError) else "UNEXPECTED_FAILURE")
            capture_failure = None
            capture = self.paths.summary / "response-evidence"
            if capture.is_dir():
                try:
                    release.write(capture / ("validation-" + code + ".json"),
                                  {"reason_code": code, "approved": False})
                except Exception:
                    capture_failure = "EVIDENCE_VALIDATION_WRITE_FAILED"
            self.db.execute("UPDATE requests SET status='unresolved',dispatches=?,responses=?,usage=?,waiting=?,error=? WHERE id=?",
                            (release.calls["generation_post"], int(release.last_response is not None),
                             json.dumps(release.last_response), time.monotonic() - started,
                             json.dumps({"reason_code": code, "capture_failure_code": capture_failure,
                                         "retry": False, "worker_cessation": "UNKNOWN"}), self.paths.profile.task_id))
            self.db.commit()
            raise Blocked("Summary attempt unresolved: " + code + "; no retry.", code=code) from None


class SummaryService:
    def __init__(self, paths=None, release=None):
        self.paths = paths if paths is not None else Paths()
        if release is not None and release.paths != self.paths:
            raise Blocked("Summary release/state scope mismatch.")
        self.release = release

    def present(self):
        work = self.paths.check(self.paths.summary)
        if (work / "state.sqlite3").is_file():
            return True
        if work.exists() or work.is_symlink():
            raise Blocked("Incomplete I13 summary destination; review required.")
        return False

    def saved(self, actor):
        permission(actor)
        if not self.present():
            return []
        with closing(SummaryApp(self.paths, readonly=True)) as app:
            app.latest(actor)
            return [app.status(actor, self.paths.profile.task_id)]

    def run(self, actor, command, request_id=None, **approval):
        permission(actor)
        if command not in ("request", "review", "status", "repeat", "approve", "revoke"):
            raise Blocked("Unknown summary operation.")
        present = self.present()
        if command == "request" and present:
            # Metadata-only reuse before release/client construction or metadata calls.
            with closing(SummaryApp(self.paths, readonly=True)) as app:
                app.latest(actor)
                result = app.repeat(actor, self.paths.profile.task_id)
                return result, app.status(actor, self.paths.profile.task_id)
        if command == "request":
            if self.release is None:
                raise Blocked("I13 generation unreleased.")
            self.release.validate(actor)
            work = self.paths.check(self.paths.summary)
            work.mkdir(parents=True, exist_ok=False)
            self.paths.check(work / ".writer.lock")
            with WriterLock(work), closing(SummaryApp(self.paths, create=True)) as app:
                result = app.new_request(actor, self.release)
                return result, app.status(actor, self.paths.profile.task_id)
        if not present or request_id != self.paths.profile.task_id:
            raise Blocked("Select the saved I13 summary first.")
        readonly = command in ("review", "status", "repeat")
        self.paths.check(self.paths.summary / ".writer.lock")
        with WriterLock(self.paths.summary), closing(SummaryApp(self.paths, readonly=readonly)) as app:
            app.latest(actor)
            result = (app.approve(actor, request_id, **approval) if command == "approve" else
                      getattr(app, command)(actor, request_id))
            return result, app.status(actor, self.paths.profile.task_id)
