"""Fictional mocked responses only: no server requests or real attempt markers."""

import contextlib
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import test_live as live_fixtures
from src.project_local import ollama
from src.project_local.app import App, Blocked


Response = live_fixtures.Response
observations = live_fixtures.observations


class CaptureTests(unittest.TestCase):
    # Reuse setup without rediscovering/rerunning all inherited transport tests.
    setUp = live_fixtures.LiveTests.setUp
    tearDown = live_fixtures.LiveTests.tearDown
    def run_response(self, response):
        work = self.root / "live-capture"
        client = ollama.OllamaClient(observations())
        self.connection.getresponse.return_value = response
        app = App(work=work, client=client)
        try:
            try:
                result = app.request("alice")
            except Blocked as error:
                result = {"blocked_code": error.code}
            row = dict(app.db.execute("SELECT * FROM requests").fetchone())
            # A repeat never gets another transport call, including after capture errors.
            with self.assertRaises(Blocked):
                app.request("alice")
        finally:
            app.close()
        self.connection.request.assert_called_once()
        self.assertIsNone(row["approval"])
        self.assertEqual(row["dispatches"], 1)
        self.assertEqual(row["responses"], 1)
        return result, row, work / "response-evidence"

    def payload(self, **overrides):
        return {"model": "qwen3:4b", "done": True, "done_reason": "stop",
                "response": "# Fictional summary", **overrides}

    def check_failure(self, payload, expected):
        response = Response(payload)
        original = response.raw
        result, row, folder = self.run_response(response)
        self.assertEqual(result["blocked_code"], expected)
        self.assertEqual(row["status"], "unresolved")
        self.assertEqual(json.loads(row["error"])["reason_code"], expected)
        self.assertEqual((folder / "response.bin").read_bytes(), original)
        transport = json.loads((folder / "transport.json").read_text())
        self.assertEqual(transport["response_sha256"], hashlib.sha256(original).hexdigest())
        self.assertEqual(transport["response_bytes"], len(original))
        self.assertTrue((folder / ("validation-" + expected + ".json")).exists())
        return folder

    def test_missing_final_is_distinct_and_raw_saved_before_validation(self):
        payload = self.payload()
        del payload["response"]
        self.check_failure(payload, "FINAL_RESPONSE_MISSING")

    def test_empty_final_is_distinct(self):
        self.check_failure(self.payload(response="  \n"), "FINAL_RESPONSE_EMPTY")

    def test_thinking_only_never_becomes_final_output(self):
        folder = self.check_failure(self.payload(response="", thinking="Fictional internal notes"),
                                    "FINAL_RESPONSE_EMPTY")
        fields = json.loads((folder / "fields.json").read_text())
        self.assertEqual(fields["thinking"]["value"], "Fictional internal notes")
        self.assertEqual(fields["response"]["value"], "")
        self.assertFalse(list(folder.parent.glob("*.md")))

    def test_wrong_final_type(self):
        self.check_failure(self.payload(response=["synthetic"]), "FINAL_RESPONSE_NOT_TEXT")

    def test_nul_final_rejected(self):
        self.check_failure(self.payload(response="bad\x00text"), "FINAL_RESPONSE_NUL")

    def test_length_with_empty_final_is_empty_reason_not_token_root_cause(self):
        folder = self.check_failure(self.payload(response="", done_reason="length", eval_count=768),
                                    "FINAL_RESPONSE_EMPTY")
        completion = json.loads((folder / "completion.json").read_text())
        self.assertEqual(completion["done_reason"], "length")
        self.assertEqual(completion["eval_count"], 768)

    def test_length_with_nonempty_final_stays_unapproved_draft(self):
        result, row, folder = self.run_response(Response(self.payload(done_reason="length", thinking="synthetic notes")))
        self.assertEqual(result["status"], "draft")
        self.assertFalse(result["approved"])
        self.assertEqual(row["status"], "draft")
        self.assertTrue((folder / "validation-DRAFT_VALIDATED.json").exists())
        artifact = next(folder.parent.glob("*.md")).read_text()
        self.assertNotIn("synthetic notes", artifact)

    def test_malformed_json_preserved_and_reason_saved(self):
        result, row, folder = self.run_response(Response(raw=b'{broken fictional json'))
        self.assertEqual(result["blocked_code"], "RESPONSE_JSON_INVALID")
        self.assertEqual((folder / "response.bin").read_bytes(), b'{broken fictional json')
        self.assertEqual(json.loads(row["error"])["reason_code"], "RESPONSE_JSON_INVALID")

    def test_nonobject_json_preserved_and_reason_saved(self):
        result, row, folder = self.run_response(Response(raw=b'["fictional"]'))
        self.assertEqual(result["blocked_code"], "RESPONSE_NOT_OBJECT")
        self.assertEqual((folder / "response.bin").read_bytes(), b'["fictional"]')

    def test_server_error_text_never_in_normal_error_or_metadata(self):
        secret_fixture = "SYNTHETIC_DO_NOT_EXPOSE"
        folder = self.check_failure(self.payload(error=secret_fixture), "SERVER_ERROR_PRESENT")
        with contextlib.closing(__import__("sqlite3").connect(folder.parent / "state.sqlite3")) as db:
            row = db.execute("SELECT error,usage FROM requests").fetchone()
        self.assertNotIn(secret_fixture, " ".join(row))
        self.assertIn(secret_fixture.encode(), (folder / "response.bin").read_bytes())

    def test_raw_write_failure_is_explicit_and_fail_closed(self):
        original = ollama.evidence_write
        def fail_raw(path, *args):
            if path.name == "response.bin":
                raise ollama.CaptureError("safe", code="EVIDENCE_RAW_WRITE_FAILED")
            return original(path, *args)
        with patch.object(ollama, "evidence_write", side_effect=fail_raw):
            result, row, folder = self.run_response(Response(self.payload()))
        self.assertEqual(result["blocked_code"], "EVIDENCE_RAW_WRITE_FAILED")
        self.assertEqual(row["status"], "unresolved")
        self.assertFalse(list(folder.parent.glob("*.md")))

    def test_fields_write_failure_preserves_raw_and_blocks_draft(self):
        original = ollama.evidence_write
        def fail_fields(path, *args):
            if path.name == "fields.json":
                raise ollama.CaptureError("safe", code="EVIDENCE_FIELDS_WRITE_FAILED")
            return original(path, *args)
        with patch.object(ollama, "evidence_write", side_effect=fail_fields):
            result, row, folder = self.run_response(Response(self.payload()))
        self.assertEqual(result["blocked_code"], "EVIDENCE_FIELDS_WRITE_FAILED")
        self.assertTrue((folder / "response.bin").exists())
        self.assertEqual(row["status"], "unresolved")

    def test_validation_write_failure_preserves_primary_reason_in_database(self):
        original = ollama.evidence_write
        def fail_validation(path, *args):
            if path.name.startswith("validation-"):
                raise ollama.CaptureError("safe", code="EVIDENCE_VALIDATION_WRITE_FAILED")
            return original(path, *args)
        with patch.object(ollama, "evidence_write", side_effect=fail_validation):
            result, row, folder = self.run_response(Response(self.payload(response="")))
        error = json.loads(row["error"])
        self.assertEqual(error["reason_code"], "FINAL_RESPONSE_EMPTY")
        self.assertEqual(error["capture_failure_code"], "EVIDENCE_VALIDATION_WRITE_FAILED")

    def test_success_capture_failure_cannot_deliver_or_approve_artifact(self):
        original = ollama.evidence_write
        def fail_validation(path, *args):
            if path.name.startswith("validation-"):
                raise ollama.CaptureError("safe", code="EVIDENCE_VALIDATION_WRITE_FAILED")
            return original(path, *args)
        with patch.object(ollama, "evidence_write", side_effect=fail_validation):
            result, row, folder = self.run_response(Response(self.payload()))
        self.assertEqual(result["blocked_code"], "EVIDENCE_VALIDATION_WRITE_FAILED")
        self.assertEqual(row["status"], "unresolved")
        with contextlib.closing(App(work=folder.parent, client=ollama.OllamaClient(observations()))) as app:
            with self.assertRaises(Blocked):
                app.review("alice", row["id"])

    def test_incomplete_generation_distinguished(self):
        self.check_failure(self.payload(done=False), "GENERATION_INCOMPLETE")

    def test_model_mismatch_hides_arbitrary_server_model_from_normal_metadata(self):
        folder = self.check_failure(self.payload(model="SYNTHETIC_PRIVATE_MODEL"), "RESPONSE_MODEL_MISMATCH")
        metadata = (folder / "completion.json").read_text()
        self.assertNotIn("SYNTHETIC_PRIVATE_MODEL", metadata)
        self.assertIn("UNEXPECTED_MODEL", metadata)

    def test_body_limit_keeps_only_bounded_prefix_and_blocks(self):
        result, row, folder = self.run_response(Response(raw=b'x' * (ollama.BODY_LIMIT + 99),
                                                       headers={"Transfer-Encoding": "chunked"}))
        self.assertEqual(result["blocked_code"], "RESPONSE_TOO_LARGE")
        self.assertEqual((folder / "response.bin").stat().st_size, ollama.BODY_LIMIT)
        metadata = json.loads((folder / "transport.json").read_text())
        self.assertTrue(metadata["truncated_to_bound"])
        self.assertFalse(metadata["body_complete"])

    def test_evidence_writer_refuses_oversize_and_overwrite(self):
        path = self.root / "synthetic.bin"
        with self.assertRaises(ollama.CaptureError) as oversized:
            ollama.evidence_write(path, b'x' * (ollama.BODY_LIMIT + 1), ollama.BODY_LIMIT, "EVIDENCE_RAW_WRITE_FAILED")
        self.assertEqual(oversized.exception.code, "EVIDENCE_SIZE_LIMIT")
        self.assertFalse(path.exists())
        ollama.evidence_write(path, b'original fictional bytes', ollama.BODY_LIMIT, "EVIDENCE_RAW_WRITE_FAILED")
        with self.assertRaises(ollama.CaptureError):
            ollama.evidence_write(path, b'changed', ollama.BODY_LIMIT, "EVIDENCE_RAW_WRITE_FAILED")
        self.assertEqual(path.read_bytes(), b'original fictional bytes')
