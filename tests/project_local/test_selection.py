"""Offline selector evidence. Approvals and summary outputs are SIMULATED only."""
import contextlib
import io
import json
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from src.project_local import selection as s, csv_totals as csv, ollama
from src.project_local.app import App, Blocked, SOURCE, digest
from src.project_local.lifecycle import Qwen25Context
from src.project_local.__main__ import main

CONFIRM = "I reviewed and approve these exact bytes"


class SelectionTests(unittest.TestCase):
    def setUp(self):
        s.WORK.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="selector-test-", dir=s.WORK)
        self.root = Path(self.temp.name)
        self.csvroot = self.root / "csv"
        self.summary = self.root / "summary"
        self.stack = contextlib.ExitStack()
        self.stack.enter_context(patch.object(s, "WORK", self.root / "selector"))
        self.stack.enter_context(patch.object(csv, "WORK", self.csvroot))
        self.stack.enter_context(patch.object(ollama, "QWEN25_STATE", self.summary))
        self.traps = [self.stack.enter_context(patch(target, side_effect=AssertionError("FORBIDDEN")))
                      for target in ("src.project_local.__main__.OllamaClient",
                                     "src.project_local.__main__.SubstituteClient",
                                     "src.project_local.__main__.preflight",
                                     "src.project_local.ollama.OllamaClient",
                                     "src.project_local.client.SubstituteClient",
                                     "src.project_local.ollama.preflight",
                                     "src.project_local.ollama.exchange",
                                     "http.client.HTTPConnection", "socket.create_connection")]
        self.calc = self.stack.enter_context(patch.object(csv, "calculate", wraps=csv.calculate))

    def tearDown(self):
        for trap in self.traps:
            trap.assert_not_called()
        self.stack.close()
        self.temp.cleanup()

    def cli(self, goal, command="request", *extra, actor="alice", input_id=None):
        args = ["--actor", actor, "--goal", goal]
        if input_id is not None:
            args += ["--input", input_id]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main(args + [command, *extra])
        return code, json.loads(out.getvalue())

    def new_csv(self):
        code, result = self.cli(s.CSV_GOAL, input_id="supplies-v1")
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "draft")
        return result["id"]

    def approve_csv(self, rid):
        code, review = self.cli(s.CSV_GOAL, "review", rid)
        self.assertEqual(code, 0)
        args = [rid, "--source-sha256", review["source_sha256"], "--artifact-sha256", review["artifact_sha256"],
                "--expires", (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(), "--confirm", CONFIRM]
        self.assertEqual(self.cli(s.CSV_GOAL, "approve", *args)[0], 0)

    def summary_row(self, status="approved", expired=False):
        rid = str(uuid.uuid4())
        artifact = b"# SIMULATED TEST SUMMARY\nNo real approval.\n"
        with contextlib.closing(App(work=self.summary, client=Qwen25Context())) as app:
            binding = app.binding("alice", SOURCE.read_bytes())
            approval = dict(binding, artifact_sha256=digest(artifact), approver="alice",
                            expires=(datetime.now(timezone.utc) + timedelta(hours=-1 if expired else 1)).isoformat())
            app.db.execute("INSERT INTO requests(id,actor,status,binding,approval,dispatches,responses) VALUES(?,?,?,?,?,1,1)",
                           (rid,"alice",status,json.dumps(binding),json.dumps(approval) if status=="approved" else None))
            app.db.commit()
        (self.summary / (rid + ".v1.md")).write_bytes(artifact)
        return rid, artifact

    def test_csv_draft_review_approval_reuse_same_entry_point(self):
        rid = self.new_csv()
        self.assertEqual(self.calc.call_count, 1)
        self.approve_csv(rid)
        before = (s.csv_work() / "state.sqlite3").read_bytes()
        code, result = self.cli(s.CSV_GOAL, input_id="supplies-v1")
        self.assertEqual((code,result["status"],result["selected_route"]),(0,"reused","approved-result"))
        self.assertEqual(result["artifact"].encode(), (s.csv_work() / (rid + ".v1.csv")).read_bytes())
        self.assertIn("TOTAL,,,31.50",result["artifact"])
        self.assertEqual(result["request_work"],dict(reuse=1,calculations=0,model_dispatches=0,model_responses=0,
                                                    model_initializations=0,runtime_metadata_calls=0))
        self.assertEqual(self.calc.call_count,1)
        self.assertEqual(before,(s.csv_work() / "state.sqlite3").read_bytes())

    def test_no_prior_summary_selects_local_ai_without_state_or_client(self):
        code, result = self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")
        self.assertEqual((code,result["status"],result["selected_route"]),(0,"approval_required","local-ai"))
        self.assertEqual(result["required_release"],ollama.QWEN25_RELEASE_ID)
        self.assertFalse(self.summary.exists())
        self.assertFalse(self.csvroot.exists())
        self.calc.assert_not_called()

    def test_summary_approved_exact_reuse_readonly(self):
        rid, artifact = self.summary_row()
        before=(self.summary/"state.sqlite3").read_bytes()
        with patch.object(App,"request",side_effect=AssertionError("PROCESSOR_FORBIDDEN")):
            code,result=self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")
        self.assertEqual((code,result["status"]),(0,"reused"))
        self.assertEqual(result["artifact"].encode(),artifact)
        self.assertEqual(before,(self.summary/"state.sqlite3").read_bytes())
        self.calc.assert_not_called()

    def test_summary_unapproved_revoked_unresolved_inflight_no_fallback(self):
        for status in ("draft","revoked","unresolved","in_flight"):
            with self.subTest(status=status):
                self.summary_row(status)
                self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)
        self.calc.assert_not_called()

    def test_summary_expired_no_fallback(self):
        self.summary_row(expired=True)
        self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)

    def test_summary_tampered_no_fallback(self):
        rid,_=self.summary_row()
        (self.summary/(rid+".v1.md")).write_text("tampered",encoding="utf-8")
        self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)

    def test_denied_before_any_store_or_protected_reads(self):
        with patch.object(App,"read",side_effect=AssertionError("READ_FORBIDDEN")), \
             patch.object(s,"csv_prior",side_effect=AssertionError("STORE_FORBIDDEN")):
            self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1",actor="bob")[0],2)
            self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1",actor="bob")[0],2)

    def test_unknown_ambiguous_missing_cross_goal_input_no_reads(self):
        with patch.object(App,"read",side_effect=AssertionError("READ_FORBIDDEN")):
            for goal,inp in [("summarize and total","supplies-v1"),(s.CSV_GOAL,None),
                             (s.SUMMARY_GOAL,"supplies-v1"),(s.CSV_GOAL,"../secret")]:
                self.assertEqual(self.cli(goal,input_id=inp)[0],2)
        self.assertFalse(self.csvroot.exists())

    def test_csv_unapproved_blocks_no_recalculation(self):
        self.new_csv()
        self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
        self.assertEqual(self.calc.call_count,1)

    def test_csv_revoked_blocks_no_recalculation(self):
        rid=self.new_csv(); self.approve_csv(rid)
        self.assertEqual(self.cli(s.CSV_GOAL,"revoke",rid)[0],0)
        self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
        self.assertEqual(self.calc.call_count,1)

    def test_csv_expiry_tamper_context_invalidation(self):
        for field in ("expiry","artifact","source","policy","processor"):
            with self.subTest(field=field):
                # Separate registered-state root for each simulated negative.
                with patch.object(csv,"WORK",self.root/(field+"-accepted")), \
                     patch.object(s,"WORK",self.root/(field+"-selector")):
                    rid=self.new_csv(); self.approve_csv(rid)
                    work=s.csv_work()
                    if field=="artifact":
                        (work/(rid+".v1.csv")).write_text("tamper",encoding="utf-8")
                    elif field=="source":
                        with patch.object(csv,"INPUTS",{**csv.INPUTS,"supplies-v1":csv.RegisteredInput(csv.INPUTS['supplies-v1'].path,"changed",csv.INPUTS['supplies-v1'].sha256)}):
                            self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
                        continue
                    else:
                        with contextlib.closing(s.SelectorCsvApp(work)) as app:
                            row=app.row("alice",rid)
                            approval=json.loads(row["approval"])
                            if field=="expiry": approval["expires"]="2000-01-01T00:00:00+00:00"
                            else: approval[field+"_version"]="changed"
                            app.db.execute("UPDATE requests SET approval=? WHERE id=?",(json.dumps(approval),rid));app.db.commit()
                    before=self.calc.call_count
                    self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
                    self.assertEqual(self.calc.call_count,before)

    def test_malformed_never_calculates(self):
        self.assertEqual(self.cli(s.CSV_GOAL,input_id="malformed-v1")[0],2)
        self.calc.assert_not_called()

    def test_existing_i2_lookup_is_readonly_and_no_duplicate_work(self):
        with contextlib.closing(csv.CsvApp(self.csvroot,create=True)) as app:
            rid=app.request("alice")["id"]
            review=app.review("alice",rid)
            app.approve("alice",rid,review["source_sha256"],review["artifact_sha256"],
                        (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),CONFIRM)
        before=(self.csvroot/"state.sqlite3").read_bytes()
        self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[1]["status"],"reused")
        self.assertEqual(self.calc.call_count,1)
        self.assertEqual(before,(self.csvroot/"state.sqlite3").read_bytes())
        self.assertFalse(s.csv_work().exists())
        self.assertEqual(self.cli(s.CSV_GOAL,"revoke",rid)[0],2)

    def test_kind_and_metadata_overrides_block(self):
        self.assertEqual(self.cli(s.CSV_GOAL,"request","--kind","summary",input_id="supplies-v1")[0],2)
        self.assertEqual(self.cli(s.CSV_GOAL,"preflight")[0],2)

    def test_summary_changed_context_blocks(self):
        self.summary_row()
        with patch.object(ollama,"QWEN25_DIGEST","different"):
            self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)

    def test_exact_mapping_rejects_empty_case_cross_inputs_before_stores(self):
        with patch.object(s, "csv_prior", side_effect=AssertionError("STORE_FORBIDDEN")), \
             patch.object(s, "summary_prior", side_effect=AssertionError("STORE_FORBIDDEN")), \
             patch.object(App, "read", side_effect=AssertionError("READ_FORBIDDEN")):
            for goal, input_id in (("", "supplies-v1"), (s.CSV_GOAL.upper(), "supplies-v1"),
                                   (s.CSV_GOAL + " ", "supplies-v1"), (s.CSV_GOAL, ""),
                                   (s.CSV_GOAL, "malformed-v1"), (s.CSV_GOAL, "ALICE-MEETING-V1"),
                                   (s.SUMMARY_GOAL, None), (s.SUMMARY_GOAL, "alice-meeting-v1")):
                with self.subTest(goal=goal, input_id=input_id):
                    self.assertEqual(self.cli(goal,input_id=input_id)[0],2)
            for actor in (None, "", "bob", "unknown", "Alice"):
                with self.assertRaises(Blocked):
                    s.request(actor, s.CSV_GOAL, "supplies-v1")

    def test_reuse_before_csv_processor_constructor(self):
        rid = self.new_csv()
        self.approve_csv(rid)
        with patch.object(s, "SelectorCsvApp", side_effect=AssertionError("PROCESSOR_INIT_FORBIDDEN")), \
             patch.object(csv.CsvApp, "__init__", side_effect=AssertionError("PROCESSOR_INIT_FORBIDDEN")):
            code,result = self.cli(s.CSV_GOAL,input_id="supplies-v1")
        self.assertEqual((code,result["status"]),(0,"reused"))
        self.assertEqual(self.calc.call_count,1)

    def test_ineligible_current_does_not_fall_back_to_older_approved(self):
        self.new_csv()  # current draft takes precedence, no approval
        with contextlib.closing(csv.CsvApp(self.csvroot,create=True)) as app:
            rid=app.request("alice")["id"]
            review=app.review("alice",rid)
            app.approve("alice",rid,review["source_sha256"],review["artifact_sha256"],
                        (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),CONFIRM)
        before=self.calc.call_count
        with patch.object(s,"SelectorCsvApp",side_effect=AssertionError("NO_REPLACEMENT")):
            self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
        self.assertEqual(self.calc.call_count,before)

    def test_current_csv_schema_and_incomplete_accounting_block_no_fallback(self):
        for problem in ("version","missing-run","orphan-run"):
            with self.subTest(problem=problem), patch.object(s,"WORK",self.root/problem):
                rid=self.new_csv()
                with contextlib.closing(s.SelectorCsvApp(s.csv_work())) as app:
                    if problem=="version": app.db.execute("PRAGMA user_version=1")
                    elif problem=="missing-run": app.db.execute("DELETE FROM totals_runs")
                    else: app.db.execute("DELETE FROM requests")
                    app.db.commit()
                before=self.calc.call_count
                self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
                self.assertEqual(self.calc.call_count,before)

    def test_nonempty_store_missing_database_not_treated_as_no_result(self):
        for goal, input_id, work in ((s.CSV_GOAL,"supplies-v1",s.csv_work()),
                                     (s.SUMMARY_GOAL,"ALICE-MEETING-V1",self.summary)):
            work.mkdir(parents=True)
            (work/"orphan.txt").write_text("SIMULATED orphaned state",encoding="utf-8")
            self.assertEqual(self.cli(goal,input_id=input_id)[0],2)
        self.calc.assert_not_called()

    def test_summary_other_actor_state_not_new_work(self):
        self.summary_row()
        with contextlib.closing(App(work=self.summary,existing=True)) as app:
            app.db.execute("UPDATE requests SET actor='bob'")
            app.db.commit()
        self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)
        self.calc.assert_not_called()

    def test_csv_unexpected_actor_or_input_not_new_work(self):
        for problem in ("actor", "input"):
            with self.subTest(problem=problem), patch.object(s,"WORK",self.root/problem):
                self.new_csv()
                with contextlib.closing(s.SelectorCsvApp(s.csv_work())) as app:
                    if problem=="actor":app.db.execute("UPDATE requests SET actor='bob'")
                    else:app.db.execute("UPDATE totals_runs SET input_id='unknown'")
                    app.db.commit()
                before=self.calc.call_count
                self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
                self.assertEqual(before,self.calc.call_count)

    def test_summary_source_bytes_and_source_version_invalidate(self):
        self.summary_row()
        with patch.object(App,"read",return_value=b"SIMULATED changed source"):
            self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)
        with patch("src.project_local.app.SOURCE_VERSION","changed"):
            self.assertEqual(self.cli(s.SUMMARY_GOAL,input_id="ALICE-MEETING-V1")[0],2)
        self.calc.assert_not_called()

    def test_csv_source_bytes_change_does_not_recalculate(self):
        rid=self.new_csv();self.approve_csv(rid)
        with patch.object(App,"read",return_value=b"SIMULATED changed source"):
            self.assertEqual(self.cli(s.CSV_GOAL,input_id="supplies-v1")[0],2)
        self.assertEqual(self.calc.call_count,1)

    def test_earlier_summary_lifecycle_cannot_change_approval(self):
        rid,_=self.summary_row()
        before=(self.summary/"state.sqlite3").read_bytes()
        self.assertEqual(self.cli(s.SUMMARY_GOAL,"revoke",rid)[0],2)
        self.assertEqual(self.cli(s.SUMMARY_GOAL,"approve",rid,"--source-sha256","x",
            "--artifact-sha256","x","--expires","2099-01-01T00:00:00Z","--confirm",CONFIRM)[0],2)
        self.assertEqual(before,(self.summary/"state.sqlite3").read_bytes())

    def test_lifecycle_unknown_goal_or_command_before_reads(self):
        with patch.object(App,"read",side_effect=AssertionError("READ_FORBIDDEN")):
            with self.assertRaises(Blocked): s.lifecycle("alice","unknown","review","unknown")
            with self.assertRaises(Blocked): s.lifecycle("alice",s.CSV_GOAL,"close","unknown")


if __name__ == "__main__":
    unittest.main()
