"""Owner-only research commands (step 2): register-research, approve-research, renew-research, revoke-research.
Temporary folders and fictional report files only; no model, socket or provider."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.project_local.app import Blocked
from src.project_local import research as r

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def report(**change):
    value = {"topic": "Zeta Lantern Yields", "data_class": "fictional", "researched_on": "2026-11-20",
             "search_from": "2025-11-01", "search_to": "2026-11-15",
             "sources": [{"title": "Fictional Zeta almanac", "source_date": "2026-10-02", "accessed": "2026-11-20",
                          "passage": "Zeta lanterns yield 12 glows per night (fictional)."}],
             "findings": ["Zeta lanterns yield about 12 glows per night (fictional)."],
             "contradictions": "", "limits": "Fictional fixture; one source.", "confidence": "low"}
    value.update(change)
    return value


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.now = NOW
        self.store = r.ResearchStore(self.dir / "state", clock=lambda: self.now)

    def file(self, value, name="report.json"):
        path = self.dir / name
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf8")
        return str(path)

    def refused(self, call):
        with self.assertRaises(Blocked) as caught:
            call()
        return caught.exception.code

    def registered(self, **change):
        return r.register_research(self.store, "alice", self.file(report(**change)))

    def approved(self, days=None, **change):
        rec = self.registered(**change)
        return r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"], days)

    def db_unchanged(self):
        path = self.store.path
        return path.read_bytes() if path.exists() else None


class RegisterTests(Base):
    def test_good_file_becomes_one_draft_with_hashes_and_no_model_call(self):
        out = self.registered()
        self.assertEqual((out["status"], out["topic_key"], out["model_calls"], out["already_registered"]),
                         ("draft", "zeta lantern yields", 0, False))
        self.assertEqual(len(out["file_sha256"]), 64); self.assertEqual(len(out["artifact_sha256"]), 64)
        self.assertEqual(len(self.store.records()), 1)
        self.assertIn("approve-research " + out["id"], out["next"])
        stored = self.store.get(out["id"])["content"]
        self.assertEqual(stored["findings"], report()["findings"])
        self.assertEqual(len(stored["sources"][0]["passage_sha256"]), 64)

    def test_same_file_same_topic_returns_the_same_id_and_no_new_row(self):
        first = self.registered()
        second = self.registered()
        self.assertEqual((second["id"], second["already_registered"]), (first["id"], True))
        self.assertEqual(len(self.store.records()), 1)

    def test_non_owner_is_refused_before_the_file_is_opened(self):
        with patch.object(r, "read_report", side_effect=AssertionError("FILE READ BEFORE PERMISSION")):
            for actor in ("bob", "DENIED", None):
                self.assertEqual(self.refused(lambda: r.register_research(self.store, actor, "x.json")), "DENIED")
        self.assertFalse(self.store.path.exists())

    def test_bad_files_are_refused_with_a_clear_code_and_nothing_stored(self):
        cases = {
            "RESEARCH_FILE_MISSING": str(self.dir / "nope.json"),
            "RESEARCH_FILE_EMPTY": self.file("", "empty.json"),
            "RESEARCH_FILE_NOT_JSON": self.file("just some words", "words.json"),
            "RESEARCH_FILE_CONFIDENTIAL": self.file(report(limits="Contains CONFIDENTIAL notes."), "conf.json"),
        }
        binary = self.dir / "bin.json"; binary.write_bytes(b"\xff\xfe\x00\x01")
        cases_list = list(cases.items()) + [("RESEARCH_FILE_NOT_JSON", str(binary)),
                                            ("RESEARCH_FILE_NOT_JSON", self.file("[1, 2]", "list.json")),
                                            ("RESEARCH_FILE_EMPTY", self.file("   \n", "blank.json"))]
        for code, path in cases_list:
            self.assertEqual(self.refused(lambda: r.register_research(self.store, "alice", path)), code, path)
        self.assertFalse(self.store.path.exists())

    def test_incomplete_files_name_the_problem(self):
        for field in r.REQUIRED:
            value = report(); del value[field]
            with self.assertRaises(r.Refused) as caught:
                r.register_research(self.store, "alice", self.file(value))
            self.assertEqual(caught.exception.code, "RESEARCH_FILE_INCOMPLETE")
            self.assertIn(field, caught.exception.detail)
        for change in ({"sources": []}, {"findings": []}, {"findings": [""]}, {"researched_on": "30/11/2026"},
                       {"data_class": "real"}, {"confidence": "sure"}, {"search_from": "2027-01-01"},
                       {"sources": [{"title": "x"}]}, {"extra": 1}, {"topic": "   "}):
            self.assertIn(self.refused(lambda: r.register_research(self.store, "alice", self.file(report(**change)))),
                          ("RESEARCH_FILE_INCOMPLETE", "RESEARCH_TOPIC_INVALID"), change)
        self.assertFalse(self.store.path.exists())

    def test_byte_order_mark_from_powershell_is_accepted(self):
        path = self.dir / "bom.json"
        path.write_bytes(b"\xef\xbb\xbf" + json.dumps(report()).encode())
        self.assertEqual(r.register_research(self.store, "alice", str(path))["status"], "draft")


class ApproveTests(Base):
    def test_default_review_by_is_90_days(self):
        out = self.approved()
        self.assertEqual((out["status"], out["review_by"]), ("approved", (NOW + timedelta(days=90)).isoformat()))
        approval = self.store.get(out["id"])["approval"]
        self.assertEqual((approval["approver"], approval["confirmation"]), ("alice", r.CONFIRM_RESEARCH))

    def test_180_days_and_a_date_are_accepted(self):
        self.assertEqual(self.approved("180")["review_by"], (NOW + timedelta(days=180)).isoformat())
        self.assertEqual(self.approved("2027-01-15", topic="other")["review_by"], "2027-01-15T00:00:00+00:00")

    def test_181_days_past_date_and_not_a_date_are_refused_and_change_nothing(self):
        rec = self.registered()
        before = self.db_unchanged()
        for value, code in (("181", "RESEARCH_REVIEW_BY_EXCEEDS_180_DAYS"), ("2027-06-01", "RESEARCH_REVIEW_BY_EXCEEDS_180_DAYS"),
                            ("2026-11-01", "RESEARCH_REVIEW_BY_NOT_IN_FUTURE"), ("0", "RESEARCH_REVIEW_BY_NOT_IN_FUTURE"),
                            ("-3", "RESEARCH_REVIEW_BY_NOT_IN_FUTURE"), ("soon", "RESEARCH_REVIEW_BY_INVALID"),
                            ("2026-13-40", "RESEARCH_REVIEW_BY_INVALID")):
            self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"], value)), code)
        self.assertEqual(self.store.get(rec["id"])["status"], "draft")
        self.assertEqual(self.db_unchanged(), before)

    def test_wrong_hash_wrong_id_and_non_draft_are_refused(self):
        rec = self.registered()
        self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", rec["id"], "0" * 64)), "RESEARCH_REVIEWED_BYTES_CHANGED")
        self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", "not-an-id", rec["artifact_sha256"])), "RESEARCH_RECORD_ID_INVALID")
        self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", "00000000-0000-5000-8000-000000000000", "x")), "RESEARCH_RECORD_NOT_FOUND")
        r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"])
        self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"])), "RESEARCH_DRAFT_REQUIRED")
        r.revoke_research(self.store, "alice", rec["id"])
        self.assertEqual(self.refused(lambda: r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"])), "RESEARCH_DRAFT_REQUIRED")

    def test_registering_a_new_version_then_approving_supersedes_the_old_record(self):
        old = self.approved()
        new = self.registered(findings=["Zeta lanterns now yield 14 glows (fictional)."])
        self.assertEqual(new["previous_id"], old["id"])
        r.approve_research(self.store, "alice", new["id"], new["artifact_sha256"])
        self.assertEqual(self.store.get(old["id"])["status"], "superseded")
        self.assertEqual(self.store.approved("zeta lantern yields")["id"], new["id"])

    def test_non_owner_refused_for_every_command_and_nothing_read(self):
        rec = self.registered()
        before = self.db_unchanged()
        with patch.object(r.ResearchStore, "get", side_effect=AssertionError("READ BEFORE PERMISSION")):
            for call in (lambda a: r.approve_research(self.store, a, rec["id"], rec["artifact_sha256"]),
                         lambda a: r.renew_research(self.store, a, rec["id"]),
                         lambda a: r.revoke_research(self.store, a, rec["id"]),
                         lambda a: r.review_research(self.store, a, rec["id"]),
                         lambda a: r.research_records(self.store, a)):
                self.assertEqual(self.refused(lambda: call("bob")), "DENIED")
        self.assertEqual(self.db_unchanged(), before)


class RenewRevokeTests(Base):
    def test_renew_uses_90_default_180_maximum_and_not_the_7_day_meeting_cap(self):
        rec = self.approved("10")
        self.now = NOW + timedelta(days=5)
        self.assertEqual(r.renew_research(self.store, "alice", rec["id"])["review_by"], (self.now + timedelta(days=90)).isoformat())
        self.assertEqual(r.renew_research(self.store, "alice", rec["id"], "180")["review_by"], (self.now + timedelta(days=180)).isoformat())
        self.assertEqual(self.refused(lambda: r.renew_research(self.store, "alice", rec["id"], "181")), "RESEARCH_REVIEW_BY_EXCEEDS_180_DAYS")
        self.assertIn("research_renewed", [e["kind"] for e in self.store.events()])

    def test_stale_approved_record_can_be_renewed(self):
        rec = self.approved("10")
        self.now = NOW + timedelta(days=20)
        self.assertEqual(r.renew_research(self.store, "alice", rec["id"])["status"], "approved")

    def test_only_approved_records_are_renewed_and_revoked_stays_revoked(self):
        draft = self.registered()
        self.assertEqual(self.refused(lambda: r.renew_research(self.store, "alice", draft["id"])), "ONLY_APPROVED_RESEARCH_IS_RENEWED")
        r.approve_research(self.store, "alice", draft["id"], draft["artifact_sha256"])
        r.revoke_research(self.store, "alice", draft["id"])
        self.assertEqual(self.refused(lambda: r.renew_research(self.store, "alice", draft["id"])), "ONLY_APPROVED_RESEARCH_IS_RENEWED")
        self.assertEqual(self.store.get(draft["id"])["status"], "revoked")
        again = r.revoke_research(self.store, "alice", draft["id"])
        self.assertEqual((again["status"], again["already_revoked"]), ("revoked", True))
        self.assertEqual(self.registered()["status"], "revoked")    # same file again does not revive it

    def test_records_listing_is_read_only(self):
        self.registered()
        before = self.db_unchanged()
        rows = r.research_records(self.store, "alice")
        self.assertEqual([x["status"] for x in rows], ["draft"])
        self.assertEqual(self.db_unchanged(), before)


if __name__ == "__main__":
    unittest.main()
