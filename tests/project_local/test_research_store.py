"""Research store (step 1): separate research.sqlite3, states draft/approved/revoked/superseded, events.
Temporary folders only; no model, socket or provider."""
from datetime import datetime, timezone
import hashlib
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from src.project_local.app import Blocked
from src.project_local import research as r

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def content(topic="alpha", finding="Fictional finding A."):
    return {"topic_key": topic, "topic_text": topic, "researched_on": "2026-11-01", "search_from": "2026-01-01",
            "search_to": "2026-11-01", "sources": [{"title": "Fictional source", "source_date": "2026-10-01",
            "accessed": "2026-11-01", "passage": "p", "passage_sha256": hashlib.sha256(b"p").hexdigest()}],
            "findings": [finding], "contradictions": "", "limits": "Fictional.", "confidence": "low"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = r.ResearchStore(self.root, clock=lambda: NOW)

    def code(self, call):
        with self.assertRaises(Blocked) as caught:
            call()
        return caught.exception.code


class TopicKeyTests(unittest.TestCase):
    def test_lowercase_collapse_trim_and_one_trailing_full_stop(self):
        self.assertEqual(r.topic_key("  Cognitive   Decline Screening. "), "cognitive decline screening")
        self.assertEqual(r.topic_key("Alpha"), "alpha")

    def test_exact_key_no_fuzzy_match(self):
        keys = {r.topic_key(t) for t in ("wishplay retention", "wishplay retentions", "wishplay-retention",
                                          "wishplay retention trends", "cognitive decline tests")}
        self.assertEqual(len(keys), 5)

    def test_invalid_topics_refused(self):
        for bad in ("", "   ", ".", "a" * 121, "bad\x07topic", None, 5):
            with self.assertRaises(Blocked) as caught:
                r.topic_key(bad)
            self.assertEqual(caught.exception.code, "RESEARCH_TOPIC_INVALID")


class StoreTests(Base):
    def test_reading_creates_no_file_and_meeting_database_is_never_touched(self):
        self.assertEqual((self.store.records(), self.store.approved("alpha"), self.store.get("x")), ([], None, None))
        self.assertFalse((self.root / r.FILE_NAME).exists())
        self.store.save_draft(content(), lane="test")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), [r.FILE_NAME])   # no coordinator.sqlite3
        db = sqlite3.connect(self.root / r.FILE_NAME)
        tables = sorted(x[0] for x in db.execute("select name from sqlite_master where type='table'"))
        db.close()
        self.assertEqual(tables, ["events", "records"])

    def test_draft_saved_once_same_content_same_id(self):
        first, created = self.store.save_draft(content(), lane="test")
        again, created2 = self.store.save_draft(content(), lane="test")
        self.assertEqual((first["status"], created, created2, again["id"]), ("draft", True, False, first["id"]))
        self.assertEqual(len(self.store.records()), 1)
        self.assertEqual([e["kind"] for e in self.store.events()], ["research_draft_saved"])

    def test_different_content_or_topic_gets_a_different_id(self):
        a, _ = self.store.save_draft(content(), lane="test")
        b, _ = self.store.save_draft(content(finding="Other."), lane="test")
        c, _ = self.store.save_draft(content(topic="beta"), lane="test")
        self.assertEqual(len({a["id"], b["id"], c["id"]}), 3)

    def test_states_and_events(self):
        rec, _ = self.store.save_draft(content(), lane="test")
        approved = self.store.transition(rec["id"], ("draft",), "approved", refusal="X",
                                         approval={"approver": "alice"}, review_by="2027-02-28T12:00:00+00:00")
        self.assertEqual((approved["status"], approved["review_by"]), ("approved", "2027-02-28T12:00:00+00:00"))
        self.assertEqual(self.store.approved("alpha")["id"], rec["id"])
        revoked = self.store.transition(rec["id"], ("approved", "draft"), "revoked", refusal="X")
        self.assertEqual(revoked["status"], "revoked")
        self.assertIsNone(self.store.approved("alpha"))
        self.assertEqual(self.code(lambda: self.store.transition(rec["id"], ("approved",), "approved", refusal="ONLY_APPROVED")),
                         "ONLY_APPROVED")
        self.assertEqual([e["kind"] for e in self.store.events()],
                         ["research_draft_saved", "research_approved", "research_revoked"])

    def test_status_constraint_in_the_schema(self):
        self.store.save_draft(content(), lane="test")
        db = sqlite3.connect(self.root / r.FILE_NAME)
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute("update records set status='live'")
        db.close()

    def test_approving_an_update_supersedes_the_old_approved_record(self):
        old, _ = self.store.save_draft(content(), lane="test")
        self.store.transition(old["id"], ("draft",), "approved", refusal="X", approval={}, review_by="2027-01-01T00:00:00+00:00")
        new, _ = self.store.save_draft(content(finding="Updated."), lane="test", previous_id=old["id"])
        self.assertEqual(new["previous_id"], old["id"])
        self.assertEqual(self.store.approved("alpha")["id"], old["id"])       # a draft changes nothing
        self.store.transition(new["id"], ("draft",), "approved", refusal="X", approval={}, review_by="2027-01-01T00:00:00+00:00")
        self.assertEqual((self.store.get(old["id"])["status"], self.store.approved("alpha")["id"]), ("superseded", new["id"]))
        self.assertIn("research_superseded", [e["kind"] for e in self.store.events()])

    def test_revoked_record_is_never_a_base_for_an_update(self):
        old, _ = self.store.save_draft(content(), lane="test")
        self.store.transition(old["id"], ("draft",), "revoked", refusal="X")
        self.assertEqual(self.code(lambda: self.store.save_draft(content(finding="New."), lane="test", previous_id=old["id"])),
                         "RESEARCH_PREVIOUS_RECORD_NOT_USABLE")

    def test_events_hold_no_topic_or_findings_text(self):
        rec, _ = self.store.save_draft(content(topic="zebra topic", finding="ZEBRA-REVOKED-7731"), lane="test")
        self.store.transition(rec["id"], ("draft",), "revoked", refusal="X")
        text = repr(self.store.events())
        self.assertNotIn("ZEBRA", text); self.assertNotIn("zebra topic", text)


if __name__ == "__main__":
    unittest.main()
