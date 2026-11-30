"""Research fixtures (step 5): fictional files in fixtures/synthetic/research and the seed for Development/Testing.
Temporary state only; no model, socket or provider."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.app import Blocked
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH
from src.project_local import research as r

FOLDER = Path(__file__).resolve().parents[2] / "fixtures" / "synthetic" / "research"
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
GOOD = ("alpha.json", "beta.json", "gamma.json", "epsilon.json", "zeta.json", "cognitive-decline-screening.json",
        "wishplay-wishlist-reminders.json")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.store = r.ResearchStore(Path(self.tmp.name), clock=lambda: NOW)

    def refused(self, call):
        with self.assertRaises(Blocked) as caught:
            call()
        return caught.exception.code

    def send(self, text):
        router = RouterBridge(Mock(), principal="alice", response_mode="json",
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH},
                              research_lane=r.ResearchLane(self.store))      # external lane off
        body = json.dumps({"model": MODEL_ALIAS, "messages": [{"role": "user", "content": text}]}).encode()
        value = json.loads(router.handle("POST", "/v1/chat/completions", body)[2])
        return value["choices"][0]["message"]["content"], value["skarva"]


class FileTests(Base):
    def test_every_good_fixture_registers_as_a_fictional_draft(self):
        for name in GOOD:
            out = r.register_research(self.store, "alice", FOLDER / name)
            self.assertEqual(out["status"], "draft", name)
            self.assertEqual(self.store.get(out["id"])["content"]["data_class"], "fictional")
        self.assertEqual(len(self.store.records()), len(GOOD))

    def test_only_omega_contains_the_marker_and_it_is_refused(self):
        marked = sorted(p.name for p in FOLDER.glob("*.json") if "confidential" in p.read_text(encoding="utf8").lower())
        self.assertEqual(marked, ["omega.json"])
        self.assertEqual(self.refused(lambda: r.register_research(self.store, "alice", FOLDER / "omega.json")),
                         "RESEARCH_FILE_CONFIDENTIAL")

    def test_bad_fixtures_are_refused(self):
        for name, code in (("empty.json", "RESEARCH_FILE_EMPTY"), ("not-json.txt", "RESEARCH_FILE_NOT_JSON"),
                           ("incomplete.json", "RESEARCH_FILE_INCOMPLETE")):
            self.assertEqual(self.refused(lambda: r.register_research(self.store, "alice", FOLDER / "bad" / name)), code)
        self.assertEqual(self.store.records(), [])

    def test_no_delta_fixture(self):
        self.assertFalse(list(FOLDER.glob("delta*")))


class SeedTests(Base):
    def test_seed_states_and_outcomes(self):
        seeded = r.seed_fixtures(self.store, "alice", FOLDER)
        self.assertEqual({k: v["status"] for k, v in seeded.items()},
                         {"alpha": "approved", "beta": "approved", "gamma": "revoked", "epsilon": "draft",
                          "cognitive decline screening": "approved"})
        self.assertEqual(seeded["beta"]["review_by"], (NOW - timedelta(days=10)).isoformat())
        self.assertIn("research_fixture_backdated", [e["kind"] for e in self.store.events()])
        text, state = self.send("research alpha")
        self.assertEqual(state["status"], "reused"); self.assertIn("ALPHA-FINDING-1", text)
        text, state = self.send("research beta")
        self.assertEqual(state["outcome"], "stale"); self.assertNotIn("BETA-FINDING", text)
        self.assertTrue(text.endswith("Research lane not enabled. Nothing sent."))
        for topic in ("gamma", "epsilon", "delta", "cognitive decline tests"):
            text, state = self.send("research " + topic)
            self.assertEqual((state["status"], state["outcome"]), ("not_enabled", "none"), topic)
            self.assertNotIn("ZEBRA", text); self.assertNotIn("FINDING", text)
        self.assertEqual(self.send("research cognitive decline screening")[1]["status"], "reused")

    def test_seed_refuses_non_empty_state_and_non_owner(self):
        self.assertEqual(self.refused(lambda: r.seed_fixtures(self.store, "bob", FOLDER)), "DENIED")
        r.seed_fixtures(self.store, "alice", FOLDER)
        self.assertEqual(self.refused(lambda: r.seed_fixtures(self.store, "alice", FOLDER)), "RESEARCH_SEED_STATE_NOT_EMPTY")

    def test_wishplay_demo_record_is_reused_with_external_lane_off(self):
        rec = r.register_research(self.store, "alice", FOLDER / "wishplay-wishlist-reminders.json")
        r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha256"])
        text, state = self.send("Research Wishplay Wishlist Reminder Timing")
        self.assertEqual(state["status"], "reused")
        self.assertIn("WISHPLAY-DEMO-1", text); self.assertIn("Contradictions:", text)
        self.assertIn("Not real Wishplay data", text)


if __name__ == "__main__":
    unittest.main()
