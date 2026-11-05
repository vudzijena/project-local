"""I9 author checks. All procedure and result approvals are SIMULATED."""

from contextlib import ExitStack, closing, redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory, mkdtemp
import unittest
from unittest.mock import patch

from src.project_local import csv_totals, inspection_restore as r
from src.project_local.app import Blocked
from src.project_local.desktop_model import CONFIRMATION
from src.project_local.procedure import CONFIRM_PROCEDURE
from src.project_local.restore_source import ExportSourceApp, ExportSourceBackend


CHILD = r"""
import json, sys
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
from src.project_local import inspection_restore as restore

restore.WORK = Path(sys.argv[1])
source = Path(sys.argv[2])
assert not source.exists()
source_accesses = []
def audit(event, args):
    if event in ('open', 'os.listdir', 'os.scandir') and isinstance(args[0], (str, bytes)):
        if isinstance(args[0], str) and Path(args[0]).absolute().is_relative_to(source):
            source_accesses.append(event)
            raise AssertionError('Original task store access forbidden')
sys.addaudithook(audit)
names = ('src.project_local.app.App.__init__', 'src.project_local.csv_totals.calculate',
         'src.project_local.ollama.OllamaClient', 'src.project_local.client.SubstituteClient',
         'src.project_local.ollama.preflight', 'src.project_local.ollama.exchange',
         'sqlite3.connect', 'socket.create_connection', 'http.client.HTTPConnection')
with ExitStack() as stack:
    guards = {name: stack.enter_context(patch(name, side_effect=AssertionError(name))) for name in names}
    code = restore.main(['--actor', 'alice', 'restore', '--manifest-sha256', sys.argv[3]])
    counts = {name: mock.call_count for name, mock in guards.items()}
    print(json.dumps({'pid': __import__('os').getpid(), 'original_task_store_absent': not source.exists(),
                      'source_access_events': source_accesses, 'guards': counts}), file=sys.stderr)
    assert not any(counts.values()) and not source_accesses and not source.exists()
sys.exit(code)
"""


def contents(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}


class InspectionRestoreTests(unittest.TestCase):
    def setUp(self):
        self.base = r.WORK
        self.base.mkdir(parents=True, exist_ok=True)
        self.work = Path(self.enterContext(TemporaryDirectory(prefix="test-", dir=self.base))).resolve()
        self.enterContext(patch.object(r, "WORK", self.work))
        self.calc = self.enterContext(patch.object(csv_totals, "calculate", wraps=csv_totals.calculate))
        for name in ("src.project_local.ollama.OllamaClient", "src.project_local.client.SubstituteClient",
                     "src.project_local.ollama.preflight", "src.project_local.ollama.exchange",
                     "socket.create_connection", "http.client.HTTPConnection"):
            guard = self.enterContext(patch(name, side_effect=AssertionError("External/model forbidden")))
            self.addCleanup(guard.assert_not_called)

    def make_result(self, *, approve=True):
        backend = ExportSourceBackend()
        _, procedure_hash = backend.review_procedure("alice")
        expiry = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()
        backend.approve_procedure("alice", procedure_hash, expiry, CONFIRM_PROCEDURE)
        request, _ = backend.run("alice", "request")
        task = request["id"]
        reviewed, _ = backend.run("alice", "review", task)
        if approve:
            backend.run("alice", "approve", task, source_sha=reviewed["source_sha256"],
                        artifact_sha=reviewed["artifact_sha256"], expires=expiry, confirmation=CONFIRMATION)
        return task, reviewed

    def test_export_then_restore_in_child_without_original_task_store(self):
        case = Path(mkdtemp(prefix="author-simulated-", dir=self.base)).resolve()
        with TemporaryDirectory(prefix="disposable-source-", dir=case) as temporary:
            with patch.object(r, "WORK", Path(temporary)):
                task, reviewed = self.make_result()
                original = Path(temporary) / r.SOURCE
                before = contents(original)
                with closing(ExportSourceApp(original, readonly=True)) as app:
                    approval = json.loads(app.row("alice", task)["approval"])
                exported = r.export_result("alice", reviewed["artifact_sha256"])
                self.assertEqual(before, contents(original))
                self.assertEqual(exported["original_expiry"], approval["expires"])
                (Path(temporary) / r.PACKAGE).rename(case / r.PACKAGE)
        self.assertFalse(original.exists())
        self.assertEqual(self.calc.call_count, 1)
        package = contents(case / r.PACKAGE)
        self.assertEqual(set(package), set(r.LIMITS))
        self.assertEqual(package["source.csv"], reviewed["source"].encode())
        self.assertEqual(package["result.csv"], reviewed["draft"].encode())
        self.assertEqual(json.loads(package["provenance.json"])["binding"], reviewed["provenance"])
        self.assertEqual(json.loads(package["approval-history.json"])["result_approval"], approval)
        pin = exported["manifest_sha256"]
        (case / "reviewed-manifest.sha256").write_text(pin + "\n", encoding="ascii")
        child = subprocess.run([sys.executable, "-B", "-c", CHILD, str(case), str(original), pin],
                               capture_output=True, timeout=30)
        (case / "child-stdout.json").write_bytes(child.stdout)
        (case / "child-stderr.txt").write_bytes(child.stderr)
        self.assertEqual(child.returncode, 0, child.stderr.decode())
        audit = json.loads(child.stderr)
        self.assertTrue(audit["original_task_store_absent"])
        self.assertFalse(audit["source_access_events"])
        self.assertEqual(set(audit["guards"].values()), {0})
        output = json.loads(child.stdout)
        self.assertEqual(output["status"], "inspection_only")
        self.assertIs(output["approved_reuse_eligible"], False)
        self.assertEqual(output["approval_current_validity"], "not established")
        self.assertEqual(output["historical_approval"]["result_approval"]["expires"], approval["expires"])
        self.assertEqual(output["csv"].encode(), package["result.csv"])
        self.assertEqual(contents(case / r.RESTORED), package)
        self.assertEqual(contents(case / r.PACKAGE), package)
        with patch.object(r, "WORK", case), patch.object(r, "SOURCE", r.RESTORED):
            with self.assertRaises(Blocked):
                ExportSourceBackend().run("alice", "repeat", task)
        print(f"I9 SIMULATED: child {audit['pid']}; evidence {case.name}; manifest {pin}")

    def test_denied_before_path_or_content_checks(self):
        with patch.object(r, "destination", side_effect=AssertionError("Unexpected path access")) as probe:
            for operation in (r.export_result, r.restore):
                with self.assertRaisesRegex(r.RestoreBlocked, "Denied"):
                    operation("bob", r.RESULT_HASH)
            probe.assert_not_called()
        self.calc.assert_not_called()

    def test_export_requires_separate_approval_and_exact_reviewed_hash(self):
        _, reviewed = self.make_result(approve=False)
        with self.assertRaisesRegex(r.RestoreBlocked, "approved result"):
            r.export_result("alice", reviewed["artifact_sha256"])
        with self.assertRaisesRegex(r.RestoreBlocked, "reviewed SHA-256"):
            r.export_result("alice", "0" * 64)
        self.assertFalse((self.work / r.PACKAGE).exists())
        self.assertEqual(self.calc.call_count, 1)

    def test_invalid_package_and_collisions_leave_no_restore_or_overwrite(self):
        _, reviewed = self.make_result()
        pin = r.export_result("alice", reviewed["artifact_sha256"])["manifest_sha256"]
        package, dest = self.work / r.PACKAGE, self.work / r.RESTORED
        original = contents(package)
        for name, data, digest in (("result.csv", None, pin),
                                   ("source.csv", b"x", pin),
                                   ("extra.txt", b"x", pin),
                                   ("result.csv", b"x" * 65537, pin),
                                   ("manifest.json", original["manifest.json"] + b" ", pin),
                                   ("manifest.json", original["manifest.json"], "0" * 64)):
            with self.subTest(name=name, kind="missing" if data is None else len(data), digest=digest):
                path = package / name
                if data is None:
                    path.unlink()
                else:
                    path.write_bytes(data)
                stdout, stderr = StringIO(), StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(r.main(["--actor", "alice", "restore", "--manifest-sha256", digest]), 1)
                self.assertFalse(stdout.getvalue())
                self.assertTrue(stderr.getvalue().startswith("Blocked:"))
                self.assertFalse(dest.exists())
                if name in original:
                    path.write_bytes(original[name])
                else:
                    path.unlink()
        dest.write_bytes(b"existing file")
        with self.assertRaisesRegex(r.RestoreBlocked, "collision"):
            r.restore("alice", pin)
        self.assertEqual(dest.read_bytes(), b"existing file")
        dest.unlink()
        dest.mkdir()
        with self.assertRaisesRegex(r.RestoreBlocked, "collision"):
            r.restore("alice", pin)
        self.assertFalse(list(dest.iterdir()))
        self.assertEqual(contents(package), original)
        self.assertEqual(self.calc.call_count, 1)

    def test_staging_write_failure_and_late_destination_collision(self):
        _, reviewed = self.make_result()
        pin = r.export_result("alice", reviewed["artifact_sha256"])["manifest_sha256"]
        target = self.work / r.RESTORED
        original_open, original_rename = Path.open, Path.rename

        def failed_write(path, mode="r", *args, **kwargs):
            if path.name == "result.csv" and mode == "xb":
                raise OSError("simulated staging write failure")
            return original_open(path, mode, *args, **kwargs)

        with patch.object(Path, "open", failed_write), self.assertRaisesRegex(OSError, "staging write"):
            r.restore("alice", pin)
        self.assertFalse(target.exists())
        self.assertFalse(list(self.work.glob(".i9-stage-*")))

        def late_collision(path, dest):
            dest.mkdir()
            (dest / "sentinel").write_bytes(b"preserve")
            return original_rename(path, dest)

        with patch.object(Path, "rename", late_collision), self.assertRaises(FileExistsError):
            r.restore("alice", pin)
        self.assertEqual(contents(target), {"sentinel": b"preserve"})
        self.assertFalse(list(self.work.glob(".i9-stage-*")))
