"""Offline I2 tests. ALL approval actions here are SIMULATED test approvals."""

import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.project_local import csv_totals as task
from src.project_local.__main__ import main
from src.project_local.app import Blocked, digest

EXPECTED = (b"item,quantity,unit_price,line_total\nnotebooks,3,4.50,13.50\n"
            b"pens,10,1.20,12.00\nfolders,2,3.00,6.00\nTOTAL,,,31.50\n")
CONFIRM = "I reviewed and approve these exact bytes"


class CsvTotalsTests(unittest.TestCase):
    def setUp(self):
        task.WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="deterministic-", dir=task.WORK)
        self.folder = Path(self.temp.name)
        self.now = datetime(2026, 10, 30, tzinfo=timezone.utc)
        self.app = task.CsvApp(self.folder / "state", lambda: self.now, create=True)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.traps = []
        for target in ("src.project_local.__main__.preflight",
                       "src.project_local.__main__.OllamaClient",
                       "src.project_local.__main__.SubstituteClient",
                       "src.project_local.ollama.exchange",
                       "http.client.HTTPConnection", "socket.create_connection"):
            self.traps.append(self.stack.enter_context(patch(target, side_effect=AssertionError("AI/network prohibited"))))
        self.calculate = self.stack.enter_context(patch.object(task, "calculate", wraps=task.calculate))

    def tearDown(self):
        for trap in self.traps:
            self.assertEqual(trap.call_count, 0, "no application AI/runtime/network calls permitted")
        self.app.close()
        self.temp.cleanup()

    def request(self):
        return self.app.request("alice")["id"]

    def approved(self):
        request_id = self.request()
        review = self.app.review("alice", request_id)
        self.app.approve("alice", request_id, review["source_sha256"], review["artifact_sha256"],
                         (self.now + timedelta(days=1)).isoformat(), CONFIRM)
        return request_id, review

    def cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(list(args))
        return code, json.loads(output.getvalue())

    def test_registered_fixture_hashes_and_exact_output(self):
        for item in task.INPUTS.values():
            data = item.path.read_bytes()
            self.assertEqual(digest(data), item.sha256)
            self.assertNotIn(b"\r", data)
            self.assertTrue(data.endswith(b"\n"))
        result = self.app.request("alice")
        self.assertEqual((result["status"], result["approved"]), ("draft", False))
        request_id = result["id"]
        self.assertEqual(self.app.artifact(request_id).read_bytes(), EXPECTED)
        self.assertEqual(result["artifact_sha256"], digest(EXPECTED))
        review = self.app.review("alice", request_id)
        self.assertEqual(review["draft"].encode(), EXPECTED)
        self.assertEqual(review["provenance"]["processing_route"], "ordinary-python-decimal")
        self.assertEqual(review["provenance"]["arithmetic"], "Decimal")
        for forbidden in ("model", "client", "settings", "transport"):
            self.assertNotIn(forbidden, review["provenance"])
        status = self.app.status("alice", request_id)
        self.assertEqual((status["calculations"], status["dispatches"], status["responses"]), (1, 0, 0))
        self.assertIsNone(status["approved_artifact_sha256"])
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.calculate.call_count, 1)

    def test_denial_all_routes_before_reads_or_calculation(self):
        request_id, _ = self.approved()
        self.app.reads.clear()
        before = self.calculate.call_count
        for actor in (None, "", "bob", "unknown", "Alice"):
            for method in (self.app.request,):
                with self.assertRaises(Blocked):
                    method(actor)
            for method in (self.app.review, self.app.repeat, self.app.status, self.app.revoke):
                with self.assertRaises(Blocked):
                    method(actor, request_id)
            with self.assertRaises(Blocked):
                self.app.approve(actor, request_id, "", "", "", "")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.calculate.call_count, before)

    def test_unknown_kind_and_input_before_protected_read(self):
        for kind, source in (("summary", "supplies-v1"), ("csv", "supplies-v1"),
                             ("csv-totals", "unknown"), ("csv-totals", "C:/private.csv")):
            with self.assertRaises(Blocked):
                self.app.request("alice", kind, source)
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.calculate.call_count, 0)

    def test_malformed_registered_fixture_never_calculates(self):
        with self.assertRaisesRegex(Blocked, "finite"):
            self.app.request("alice", input_id="malformed-v1")
        self.assertEqual(self.calculate.call_count, 0)
        self.assertEqual(self.app.db.execute("SELECT count(*) FROM requests").fetchone()[0], 0)

    def test_invalid_schema_numeric_values_and_injection_before_calculation(self):
        bad = [b"", b"wrong,quantity,unit_price\na,1,1.00\n",
               b"item,quantity,unit_price\n", b"item,quantity,unit_price\na,1,1,extra\n",
               b"item,quantity,unit_price\na,1\n", b"item,quantity,unit_price\n,1,1\n"]
        for quantity, price in (("NaN", "1"), ("Infinity", "1"), ("1", "Infinity"),
                                ("-1", "1"), ("1.5", "1"), ("1", "-0.01"),
                                ("1", "1.001"), ("1", "1.200"), ("1", "=1+2"),
                                ("1e2", "1"), ("1", "1e2"), ("", "1"),
                                ("9" * 33, "1")):
            bad.append(("item,quantity,unit_price\na," + quantity + "," + price + "\n").encode())
        for item in ("=SUM(A1)", "+cmd", "@name", "-x", "\tname"):
            bad.append(("item,quantity,unit_price\n" + item + ",1,1\n").encode())
        bad.extend([b"item,quantity,unit_price\n\xff,1,1\n", b"x" * 65537,
                    b"item,quantity,unit_price\n" + b"a,1,1\n" * 1001])
        original = task.INPUTS["supplies-v1"]
        source = self.folder / "invalid.csv"
        for data in bad:
            with self.subTest(data=data[:90]):
                source.write_bytes(data)
                registered = task.RegisteredInput(source, original.version, digest(data))
                with patch.dict(task.INPUTS, {"supplies-v1": registered}):
                    with self.assertRaises(Blocked):
                        self.app.request("alice")
        self.assertEqual(self.calculate.call_count, 0)
        self.assertEqual(self.app.db.execute("SELECT count(*) FROM totals_runs").fetchone()[0], 0)

    def test_decimal_zero_integral_notation_and_maximum_precision(self):
        data = (b"item,quantity,unit_price\na,0,0\nb,3.0,0.10\n"
                b"c,99999999999999999999999999999999,0.01\n")
        rows = task.validate(data)
        output = self.calculate(rows).decode()
        self.assertIn("b,3,0.10,0.30\n", output)
        self.assertIn("c,99999999999999999999999999999999,0.01,999999999999999999999999999999.99\n", output)
        self.assertTrue(output.endswith("TOTAL,,,1000000000000000000000000000000.29\n"))

    def test_approval_requires_confirmation_hashes_future_aware_expiry(self):
        request_id = self.request()
        review = self.app.review("alice", request_id)
        args = ["alice", request_id, review["source_sha256"], review["artifact_sha256"],
                (self.now + timedelta(days=1)).isoformat(), CONFIRM]
        for index, value in ((2, "wrong"), (3, "wrong"), (4, "bad"),
                             (4, self.now.isoformat()), (4, "2027-01-01T00:00:00"), (5, "yes")):
            with self.subTest(index=index, value=value):
                changed = args.copy()
                changed[index] = value
                with self.assertRaises(Blocked):
                    self.app.approve(*changed)
                self.assertEqual(self.app.row("alice", request_id)["status"], "draft")
        self.assertEqual(self.calculate.call_count, 1)

    def test_calculation_deadline_and_output_size_bounds(self):
        rows = task.validate(task.INPUTS["supplies-v1"].path.read_bytes())
        with patch.object(task.time, "monotonic", side_effect=[0, 61]):
            with self.assertRaisesRegex(Blocked, "deadline"):
                self.calculate(rows)
        data = b"item,quantity,unit_price\n" + (b"a," + b"9" * 32 + b",1\n") * 1000
        self.assertLess(len(data), 65536)
        with self.assertRaisesRegex(Blocked, "output exceeds"):
            self.calculate(task.validate(data))

    def test_editable_draft_requires_review_of_exact_current_bytes(self):
        request_id = self.request()
        original = self.app.review("alice", request_id)
        edited = EXPECTED.replace(b"notebooks,", b"Notebooks,")
        self.app.artifact(request_id).write_bytes(edited)
        with self.assertRaisesRegex(Blocked, "hashes do not match"):
            self.app.approve("alice", request_id, original["source_sha256"], original["artifact_sha256"],
                             (self.now + timedelta(days=1)).isoformat(), CONFIRM)
        review = self.app.review("alice", request_id)
        self.app.approve("alice", request_id, review["source_sha256"], review["artifact_sha256"],
                         (self.now + timedelta(days=1)).isoformat(), CONFIRM)
        self.assertEqual(self.app.repeat("alice", request_id)["artifact"].encode(), edited)
        self.assertEqual(self.calculate.call_count, 1)

    def test_approved_reopen_exact_reuse_no_recalculation(self):
        request_id, review = self.approved()
        self.app.close()
        self.app = task.CsvApp(self.folder / "state", lambda: self.now, readonly=True)
        self.assertEqual(self.app.row("alice", request_id)["status"], "approved")
        before = self.app.status("alice", request_id)
        for result in (self.app.repeat("alice", request_id), self.app.request("alice")):
            self.assertEqual(result["status"], "reused")
            self.assertEqual(result["artifact"].encode(), EXPECTED)
            self.assertEqual(digest(result["artifact"].encode()), review["artifact_sha256"])
        self.assertEqual(before, self.app.status("alice", request_id))
        self.assertEqual(self.calculate.call_count, 1)

    def test_expiry_blocks_before_protected_reads_no_fallback(self):
        request_id, _ = self.approved()
        self.now += timedelta(days=2)
        self.app.reads.clear()
        with self.assertRaisesRegex(Blocked, "expired"):
            self.app.request("alice")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.calculate.call_count, 1)

    def test_revocation_blocks_before_reads_no_fallback(self):
        request_id, _ = self.approved()
        self.app.revoke("alice", request_id)
        self.app.reads.clear()
        with self.assertRaises(Blocked):
            self.app.request("alice")
        self.assertEqual(self.app.reads, [])
        self.assertEqual(self.calculate.call_count, 1)

    def test_artifact_tampering_blocks_without_recalculation(self):
        request_id, _ = self.approved()
        self.app.artifact(request_id).write_bytes(EXPECTED + b"tampered\n")
        with self.assertRaisesRegex(Blocked, "Artifact changed"):
            self.app.request("alice")
        self.assertEqual(self.calculate.call_count, 1)

    def test_changed_source_bytes_and_versions_block_without_recalculation(self):
        source = self.folder / "registered.csv"
        original = task.INPUTS["supplies-v1"]
        source.write_bytes(original.path.read_bytes())
        same = task.RegisteredInput(source, original.version, original.sha256)
        with patch.dict(task.INPUTS, {"supplies-v1": same}):
            request_id, _ = self.approved()
            source.write_bytes(source.read_bytes().replace(b"3,4.50", b"4,4.50"))
            with self.assertRaisesRegex(Blocked, "context invalidated"):
                self.app.request("alice")
            source.write_bytes(original.path.read_bytes())
            changed = task.RegisteredInput(source, original.version + "-changed", original.sha256)
            with patch.dict(task.INPUTS, {"supplies-v1": changed}):
                with self.assertRaisesRegex(Blocked, "context invalidated"):
                    self.app.repeat("alice", request_id)
        for name in ("PROCESSOR", "POLICY"):
            with patch.object(task, name, "changed"):
                with self.assertRaisesRegex(Blocked, "context invalidated"):
                    self.app.request("alice")
        self.assertEqual(self.calculate.call_count, 1)

    def test_first_request_changed_source_no_calculation(self):
        original = task.INPUTS["supplies-v1"]
        source = self.folder / "changed.csv"
        source.write_bytes(original.path.read_bytes() + b"changed\n")
        changed = task.RegisteredInput(source, original.version, original.sha256)
        with patch.dict(task.INPUTS, {"supplies-v1": changed}):
            with self.assertRaisesRegex(Blocked, "bytes changed"):
                self.app.request("alice")
        self.assertEqual(self.calculate.call_count, 0)

    def test_unresolved_calculation_never_retries_after_restart(self):
        self.calculate.side_effect = RuntimeError("simulated failure")
        with self.assertRaisesRegex(Blocked, "unresolved"):
            self.app.request("alice")
        self.app.close()
        self.app = task.CsvApp(self.folder / "state", lambda: self.now)
        with self.assertRaises(Blocked):
            self.app.request("alice")
        row = self.app.db.execute("SELECT * FROM requests").fetchone()
        self.assertEqual(row["status"], "unresolved")
        self.assertEqual((row["dispatches"], row["responses"]), (0, 0))
        self.assertEqual(self.calculate.call_count, 1)

    def test_existing_wrong_schema_never_migrated_or_created(self):
        self.app.db.execute("PRAGMA user_version=1")
        self.app.db.commit()
        before = (self.folder / "state/state.sqlite3").read_bytes()
        with self.assertRaisesRegex(Blocked, "no migration"):
            task.CsvApp(self.folder / "state", create=True)
        self.assertEqual((self.folder / "state/state.sqlite3").read_bytes(), before)
        with self.assertRaises(Blocked):
            task.CsvApp(self.folder / "absent")
        self.assertFalse((self.folder / "absent").exists())
        with self.assertRaises(Blocked):
            task.CsvApp(self.folder.parent.parent / "increment-1", create=True)

    def test_cli_complete_simulated_approval_flow_without_ai(self):
        work = self.folder / "cli"
        factory = lambda **kw: task.CsvApp(work, lambda: self.now, **kw)
        # Patch constructor only; its static selection validation stays real.
        with patch("src.project_local.__main__.CsvApp") as constructor:
            constructor.side_effect = factory
            constructor.selection.side_effect = task.CsvApp.selection
            prefix = ("--actor", "alice", "--task", "csv-totals")
            code, result = self.cli(*prefix, "--input", "supplies-v1", "request")
            self.assertEqual(code, 0)
            request_id = result["id"]
            code, review = self.cli(*prefix, "review", request_id)
            self.assertEqual((code, review["draft"].encode()), (0, EXPECTED))
            code, approval = self.cli(*prefix, "approve", request_id,
                "--source-sha256", review["source_sha256"], "--artifact-sha256", review["artifact_sha256"],
                "--expires", (self.now + timedelta(days=1)).isoformat(), "--confirm", CONFIRM)
            self.assertEqual((code, approval["status"]), (0, "approved"))
            code, reuse = self.cli(*prefix, "request")
            self.assertEqual((code, reuse["status"], reuse["artifact"].encode()), (0, "reused", EXPECTED))
            code, status = self.cli(*prefix, "status", request_id)
            self.assertEqual((code, status["calculations"], status["dispatches"], status["responses"]), (0, 1, 0, 0))
            self.assertEqual(self.cli(*prefix, "revoke", request_id)[0], 0)
            self.assertEqual(self.cli(*prefix, "repeat", request_id)[0], 2)
        self.assertEqual(self.calculate.call_count, 1)

    def test_cli_bad_selection_no_state_or_protected_reads(self):
        with patch("src.project_local.__main__.CsvApp", wraps=task.CsvApp) as constructor:
            bad = [("--actor", "bob", "--task", "csv-totals", "request"),
                   ("--actor", "alice", "--task", "csv-totals", "preflight"),
                   ("--actor", "alice", "--task", "csv-totals", "--input", "unknown", "request"),
                   ("--actor", "alice", "--task", "csv-totals", "request", "--kind", "summary"),
                   ("--actor", "alice", "--task", "csv-totals", "request", "--kind", ""),
                   ("--actor", "alice", "--task", "csv-totals", "--input", "", "request"),
                   ("--actor", "alice", "--task", "csv-totals", "--live-state", str(self.folder), "request"),
                   ("--actor", "alice", "--input", "supplies-v1", "request"),
                   ("--actor", "alice", "--task", "csv-totals", "--input", "malformed-v1", "review", "unknown")]
            for args in bad:
                with self.subTest(args=args):
                    self.assertEqual(self.cli(*args)[0], 2)
            constructor.assert_not_called()
        self.assertEqual(self.calculate.call_count, 0)


if __name__ == "__main__":
    unittest.main()
