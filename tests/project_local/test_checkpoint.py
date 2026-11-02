"""I5 author checks. Test approvals SIMULATED; real child interruptions labelled."""

import contextlib
import io
import json
import os
import queue
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.project_local import checkpoint as cp, csv_totals
from src.project_local.app import App, Blocked, digest
from src.project_local.__main__ import main

EXPECTED = (b"item,quantity,unit_price,line_total\nnotebooks,3,4.50,13.50\n"
            b"pens,10,1.20,12.00\nfolders,2,3.00,6.00\nTOTAL,,,31.50\n")
CONFIRM = "I reviewed and approve these exact bytes"
WORKER = Path(__file__).with_name("checkpoint_worker.py")


class Paused(BaseException):
    """In-process negative fixture only, NOT evidence of real process interruption."""


@unittest.skipUnless(os.name == "nt", "I5 lock contract is scoped to Windows")
class CheckpointTests(unittest.TestCase):
    def setUp(self):
        cp.WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="deterministic-", dir=cp.WORK)
        self.folder = Path(self.temp.name)
        self.work = self.folder / "state"
        self.service = cp.Recovery(self.work)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.traps = [self.stack.enter_context(patch(name, side_effect=AssertionError("AI_FORBIDDEN")))
                      for name in ("src.project_local.__main__.OllamaClient",
                                   "src.project_local.__main__.SubstituteClient",
                                   "src.project_local.__main__.preflight",
                                   "src.project_local.ollama.OllamaClient",
                                   "src.project_local.client.SubstituteClient",
                                   "src.project_local.ollama.preflight",
                                   "src.project_local.ollama.exchange", "http.client.HTTPConnection",
                                   "socket.create_connection")]
        self.calc = self.stack.enter_context(patch.object(csv_totals, "calculate", wraps=csv_totals.calculate))

    def tearDown(self):
        for trap in self.traps:
            trap.assert_not_called()
        self.temp.cleanup()

    def run_op(self, command, rid=None, **kwargs):
        return self.service.execute("alice", command, rid, **kwargs)

    def prepared(self, phase="checkpoint_persisted"):
        def pause(name, rid):
            if name == phase:
                raise Paused()
        with self.assertRaises(Paused):
            cp.Recovery(self.work, boundary=pause).execute("alice", "request")
        with contextlib.closing(sqlite3.connect(self.work / "state.sqlite3")) as db:
            return db.execute("SELECT id FROM requests").fetchone()[0]

    def artifact(self, rid):
        return self.work / (rid + ".v1.csv")

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.work.iterdir()
                if p.is_file() and p.name != ".writer.lock"}

    def mutate(self, sql, args=()):
        with self.service.operation("alice") as app:
            app.db.execute(sql, args)
            app.db.commit()

    def approve(self, rid):
        review = self.run_op("review", rid)
        return self.run_op("approve", rid, source_sha=review["source_sha256"],
                           artifact_sha=review["artifact_sha256"],
                           expires=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat(), confirmation=CONFIRM)

    def test_normal_draft_total_context_checkpoint_no_approval(self):
        result = self.run_op("request")
        self.assertEqual((result["status"], result["approved"], result["calculations"]), ("draft", False, 1))
        self.assertEqual((result["dispatches"], result["responses"]), (0, 0))
        self.assertEqual(self.artifact(result["id"]).read_bytes(), EXPECTED)
        self.assertEqual(result["artifact_sha256"], digest(EXPECTED))
        self.assertEqual(result["provenance"]["checkpoint_version"], 1)
        with self.service.operation("alice", readonly=True) as app:
            row = app.db.execute("SELECT * FROM checkpoints").fetchone()
            self.assertEqual(row["artifact"], EXPECTED)
            self.assertIsNone(app.row("alice", result["id"])["approval"])
        self.assertEqual(self.calc.call_count, 1)

    def test_in_process_boundary_fixture_exact_idempotence_no_auto_request(self):
        rid = self.prepared()
        self.assertFalse(self.artifact(rid).exists())
        with self.assertRaises(Blocked): self.run_op("request")
        recovered = self.run_op("recover")
        self.assertEqual((recovered["id"], recovered["status"], recovered["approved"]), (rid, "draft", False))
        self.assertEqual(self.artifact(rid).read_bytes(), EXPECTED)
        before = self.snapshot()
        self.assertEqual(self.run_op("recover")["recovery_action"], "already_complete")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_after_publication_fixture_matches_output_no_second_artifact(self):
        rid = self.prepared("published")
        self.assertEqual(self.artifact(rid).read_bytes(), EXPECTED)
        self.assertEqual(self.run_op("recover")["recovery_action"], "matched_published_output")
        self.assertEqual(len(list(self.work.glob("*.v1.csv"))), 1)
        self.assertEqual(self.calc.call_count, 1)

    def test_denied_before_inspection_recovery_or_state_creation(self):
        for actor in (None, "", "bob", "unknown", "Alice"):
            for command in ("request", "recover", "review", "status", "approve", "repeat", "revoke"):
                with self.subTest(actor=actor, command=command), patch.object(App, "read", side_effect=AssertionError("READ_FORBIDDEN")):
                    with self.assertRaises(Blocked): self.service.execute(actor, command, "unknown")
        self.assertFalse(self.work.exists())
        self.calc.assert_not_called()

    def test_missing_task_no_implicit_creation_or_calculation(self):
        with self.assertRaises(Blocked): self.run_op("recover")
        self.assertFalse(self.work.exists())
        self.calc.assert_not_called()

    def test_missing_checkpoint_blocks_without_mutation(self):
        self.prepared()
        self.mutate("DELETE FROM checkpoints")
        before = self.snapshot()
        with self.assertRaisesRegex(Blocked, "Missing checkpoint"): self.run_op("recover")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_corrupt_checkpoint_body_metadata_and_hash_blocks(self):
        for field, value in (("artifact", b"bad"), ("metadata", "{"),
                             ("artifact_sha256", "wrong"), ("checkpoint_sha256", "wrong")):
            with self.subTest(field=field):
                with patch.object(self, "work", self.folder / field):
                    self.service = cp.Recovery(self.work)
                    self.prepared()
                    self.mutate("UPDATE checkpoints SET " + field + "=?", (value,))
                    before = self.snapshot()
                    with self.assertRaises(Blocked): self.run_op("recover")
                    self.assertEqual(before, self.snapshot())

    def test_changed_source_and_processing_context_blocks(self):
        self.prepared()
        before = self.snapshot()
        with patch.object(App, "read", return_value=b"SIMULATED changed source"):
            with self.assertRaises(Blocked): self.run_op("recover")
        for module, field in ((csv_totals, "PROCESSOR"), (csv_totals, "POLICY"), (cp, "CHECKPOINT_VERSION")):
            with patch.object(module, field, "changed"):
                with self.assertRaises(Blocked): self.run_op("recover")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_mismatched_partial_output_never_overwritten(self):
        rid = self.prepared()
        self.artifact(rid).write_bytes(b"partial or foreign output")
        before = self.snapshot()
        with self.assertRaisesRegex(Blocked, "mismatch"): self.run_op("recover")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_computing_unresolved_approved_revoked_ambiguity_blocks(self):
        for status in ("computing", "unresolved", "approved", "revoked"):
            with self.subTest(status=status), patch.object(self, "work", self.folder / status):
                self.service = cp.Recovery(self.work)
                self.prepared()
                self.mutate("UPDATE requests SET status=?", (status,))
                before = self.snapshot()
                with self.assertRaises(Blocked): self.run_op("recover")
                self.assertEqual(before, self.snapshot())

    def test_completed_missing_output_blocks_no_replacement(self):
        rid = self.run_op("request")["id"]
        self.artifact(rid).unlink()  # only this new disposable I5 fixture
        with self.assertRaises(Blocked): self.run_op("recover")
        self.assertFalse(self.artifact(rid).exists())
        self.assertEqual(self.calc.call_count, 1)

    def test_wrong_schema_not_migrated(self):
        self.prepared()
        self.mutate("PRAGMA user_version=99")
        before = self.snapshot()
        with self.assertRaises(Blocked): self.run_op("recover")
        self.assertEqual(before, self.snapshot())

    def test_multiple_or_mismatched_task_accounting_blocks(self):
        for problem in ("multiple", "checkpoint-id", "calculations", "approval", "error", "binding"):
            with self.subTest(problem=problem), patch.object(self, "work", self.folder / problem):
                self.service = cp.Recovery(self.work)
                self.prepared()
                if problem == "multiple":
                    self.mutate("INSERT INTO requests(id,actor,status,binding) SELECT ?,actor,status,binding FROM requests", ("other-task",))
                elif problem == "checkpoint-id":self.mutate("UPDATE checkpoints SET id='other-task'")
                elif problem == "calculations":self.mutate("UPDATE totals_runs SET calculations=2")
                elif problem == "approval":self.mutate("UPDATE requests SET approval='{}'")
                elif problem == "error":self.mutate("UPDATE requests SET error='ambiguous write'")
                else:self.mutate("UPDATE requests SET binding='{' ")
                before = self.snapshot()
                with self.assertRaises(Blocked):self.run_op("recover")
                self.assertEqual(before, self.snapshot())

    def test_expired_approval_no_regeneration(self):
        rid = self.run_op("request")["id"]
        self.approve(rid)
        with self.service.operation("alice") as app:
            approval = json.loads(app.row("alice", rid)["approval"])
            approval["expires"] = "2000-01-01T00:00:00Z"
            app.db.execute("UPDATE requests SET approval=?", (json.dumps(approval),))
            app.db.commit()
        before = self.snapshot()
        with self.assertRaises(Blocked):self.run_op("request")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_tampered_approved_bytes_block_existing_reuse(self):
        rid = self.run_op("request")["id"]
        self.approve(rid)
        self.artifact(rid).write_bytes(EXPECTED + b"tampered\n")
        before = self.snapshot()
        with self.assertRaises(Blocked):self.run_op("request")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_unexpected_extra_artifact_blocks_single_task_recovery(self):
        self.prepared()
        (self.work / "other.v1.csv").write_bytes(b"foreign output")
        before = self.snapshot()
        with self.assertRaisesRegex(Blocked, "extra artifact"):self.run_op("recover")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_calculation_error_unresolved_no_checkpoint_or_retry(self):
        self.calc.side_effect = RuntimeError("SIMULATED deterministic error")
        with self.assertRaises(Blocked):self.run_op("request")
        before = self.snapshot()
        with self.assertRaises(Blocked):self.run_op("recover")
        with self.assertRaises(Blocked):self.run_op("request")
        self.assertEqual(before, self.snapshot())
        self.assertEqual(self.calc.call_count, 1)

    def test_checkpoint_oversize_blob_metadata_and_source_version(self):
        for field in ("artifact", "metadata", "source-version"):
            with self.subTest(field=field), patch.object(self, "work", self.folder / field):
                self.service = cp.Recovery(self.work)
                self.prepared()
                if field == "source-version":
                    old = csv_totals.INPUTS["supplies-v1"]
                    changed = csv_totals.RegisteredInput(old.path, "changed", old.sha256)
                    with patch.dict(csv_totals.INPUTS, {"supplies-v1": changed}):
                        with self.assertRaises(Blocked):self.run_op("recover")
                else:
                    self.mutate("UPDATE checkpoints SET " + field + "=?", (b"x" * 65537 if field == "artifact" else "x" * 65537,))
                    before = self.snapshot()
                    with self.assertRaises(Blocked):self.run_op("recover")
                    self.assertEqual(before, self.snapshot())

    def test_orphan_without_database_and_adapter_external_path_block(self):
        self.work.mkdir()
        (self.work / "orphan.v1.csv").write_bytes(b"orphan")
        with self.assertRaises(Blocked):self.run_op("request")
        self.assertFalse((self.work / "state.sqlite3").exists())
        with self.assertRaises(Blocked):cp.CheckpointApp(csv_totals.WORK, create=True)
        self.calc.assert_not_called()

    def test_later_explicit_simulated_approval_reuse_expiry_revocation(self):
        rid = self.prepared()
        self.run_op("recover")
        with self.assertRaises(Blocked): self.run_op("repeat", rid)
        with self.assertRaises(Blocked):
            self.run_op("approve", rid, source_sha="wrong", artifact_sha="wrong", expires="bad", confirmation="yes")
        self.approve(rid)
        with self.assertRaises(Blocked): self.run_op("recover")
        self.assertEqual(self.run_op("request")["artifact"].encode(), EXPECTED)
        self.run_op("revoke", rid)
        with self.assertRaises(Blocked): self.run_op("recover")
        with self.assertRaises(Blocked): self.run_op("repeat", rid)
        self.assertEqual(self.calc.call_count, 1)

    def test_cli_explicit_mode_recovery_and_no_overrides(self):
        original = cp.Recovery
        with patch.object(cp, "Recovery", side_effect=lambda: original(self.work)):
            def invoke(args):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    code = main(args)
                return code, json.loads(output.getvalue())
            prefix = ["--actor", "alice", "--checkpoint-csv"]
            code, draft = invoke(prefix + ["request"])
            self.assertEqual((code, draft["status"]), (0, "draft"))
            self.assertEqual(invoke(prefix + ["recover"])[1]["recovery_action"], "already_complete")
            for args in (["--actor", "alice", "recover"], prefix + ["preflight"],
                         prefix + ["--input", "unknown", "request"],
                         prefix + ["request", "--kind", "csv"], prefix + ["--live-state", str(self.folder), "request"]):
                self.assertEqual(invoke(args)[0], 2)
        self.assertEqual(self.calc.call_count, 1)

    def child(self, command, phase="none", actor="alice"):
        return subprocess.Popen([sys.executable, "-I", "-S", "-B", str(WORKER), str(self.work), command, phase, actor],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                cwd=Path(__file__).resolve().parents[2])

    def call_child(self, command, actor="alice"):
        process = self.child(command, actor=actor)
        try:
            output, error = process.communicate(timeout=10)
        except BaseException:
            process.kill(); process.communicate(timeout=10)
            raise
        self.assertEqual(error, "")
        audit = json.loads((self.folder / ("audit-" + str(process.pid) + ".json")).read_text())
        self.assertTrue(all(value == 0 for value in audit["ai_network_calls"].values()))
        return process, json.loads(output), audit

    def interrupted_process(self, phase):
        writer = self.child("request", phase)
        lines = queue.Queue()
        reader = threading.Thread(target=lambda: lines.put(writer.stdout.readline()), daemon=True)
        reader.start()
        capture = {"boundary": phase, "writer_pid": writer.pid}
        try:
            marker = json.loads(lines.get(timeout=10))
            reader.join(timeout=1)
            self.assertEqual(marker["phase"], phase)
            self.assertIsNone(writer.poll())
            rid = marker["id"]
            with contextlib.closing(sqlite3.connect((self.work / "state.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
                checkpoint_row = db.execute("SELECT artifact,metadata,checkpoint_sha256 FROM checkpoints WHERE id=?", (rid,)).fetchone()
                prepared = checkpoint_row[0]
                self.assertEqual(digest(cp.canonical(json.loads(checkpoint_row[1])).encode()), checkpoint_row[2])
                self.assertEqual(db.execute("SELECT status FROM requests").fetchone()[0], "prepared")
            self.assertEqual(prepared, EXPECTED)
            self.assertEqual(self.artifact(rid).exists(), phase == "published")
            active_snapshot = self.snapshot()
            capture["active_contenders"] = []
            for command in ("request", "recover"):
                contender, result, audit = self.call_child(command)
                self.assertEqual(contender.returncode, 2)
                self.assertIn("writer active", result["reason"])
                self.assertEqual((audit["calculations"], audit["protected_reads"], audit["store_openings"]), (0, 0, 0))
                self.assertEqual(audit["publications"], 0)
                self.assertIsNone(writer.poll())
                capture["active_contenders"].append({"pid": contender.pid, "result": result, "audit": audit})
            self.assertEqual(active_snapshot, self.snapshot())
            capture["alive_before_kill"] = writer.poll() is None
            writer.kill()
            unused, error = writer.communicate(timeout=10)
            capture["writer_exit_after_kill"] = writer.returncode
            self.assertNotEqual(writer.returncode, 0)
            self.assertEqual(error, "")
            recovery, result, audit = self.call_child("recover")
            self.assertEqual(recovery.returncode, 0)
            self.assertEqual((result["id"], result["status"], result["approved"], result["calculations"]), (rid, "draft", False, 1))
            self.assertEqual(self.artifact(rid).read_bytes(), prepared)
            self.assertEqual(audit["calculations"], 0)
            self.assertEqual(audit["publications"], int(phase == "checkpoint_persisted"))
            with contextlib.closing(sqlite3.connect((self.work / "state.sqlite3").as_uri() + "?mode=ro", uri=True)) as db:
                stored = db.execute("SELECT id,status,approval,dispatches,responses FROM requests").fetchone()
                self.assertEqual(stored, (rid, "draft", None, 0, 0))
                self.assertEqual(db.execute("SELECT artifact FROM checkpoints").fetchone()[0], prepared)
            completed = self.snapshot()
            again, repeated, second_audit = self.call_child("recover")
            self.assertEqual(again.returncode, 0)
            self.assertEqual(repeated["id"], rid)
            self.assertEqual(repeated["recovery_action"], "already_complete")
            self.assertEqual(completed, self.snapshot())
            self.assertEqual(second_audit["publications"], 0)
            self.assertEqual(len(list(self.work.glob("*.v1.csv"))), 1)
            events = [json.loads(line) for line in (self.folder / "process-events.jsonl").read_text().splitlines()]
            self.assertEqual(sum(e["event"] == "calculate" for e in events), 1)
            self.assertEqual(sum(e["event"] == "publish" for e in events), 1)
            self.assertFalse(any(e["event"] == "prohibited_ai_network" for e in events))
            capture.update({"task_id": rid, "checkpoint_artifact_sha256": digest(prepared),
                            "checkpoint_metadata_sha256": checkpoint_row[2], "artifact_sha256": digest(self.artifact(rid).read_bytes()),
                            "checkpoint_metadata": json.loads(checkpoint_row[1]),
                            "checkpoint_artifact_utf8": prepared.decode("utf-8"),
                            "published_artifact_utf8": self.artifact(rid).read_bytes().decode("utf-8"),
                            "stored_after_recovery": {"id": stored[0], "status": stored[1], "approval": stored[2],
                                                      "dispatches": stored[3], "responses": stored[4]},
                            "recovery_pid": recovery.pid, "result": result, "recovery_audit": audit,
                            "idempotent_recovery_pid": again.pid, "idempotent_result": repeated,
                            "idempotent_audit": second_audit, "calculation_events": 1, "events": events})
            # Durable bounded fictional author evidence; do not clean this capture.
            destination = cp.WORK / ("interruption-" + phase + "-" + str(writer.pid) + ".json")
            with destination.open("x", encoding="utf-8") as stream: json.dump(capture, stream, indent=2, sort_keys=True)
            print("I5 REAL CHILD:", phase, "writer", writer.pid, "exit", writer.returncode,
                  "recovery", recovery.pid, "calculations1, draft/unapproved, exact bytes, idempotent")
        finally:
            if writer.poll() is None:
                writer.kill(); writer.communicate(timeout=10)
            if writer.stdout: writer.stdout.close()
            if writer.stderr: writer.stderr.close()

    def test_REAL_child_checkpoint_before_publication_recovery_and_exclusion(self):
        self.interrupted_process("checkpoint_persisted")

    def test_REAL_child_published_before_completion_recovery_and_exclusion(self):
        self.interrupted_process("published")


if __name__ == "__main__":
    unittest.main()
