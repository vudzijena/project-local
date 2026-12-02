"""Router (step 3): fixed phrase "research <topic>" -> lane RESEARCH, rule fixed-research-phrase. Permission and
model name are checked first; free text mentioning research stays OPEN_LOCAL. No model, socket or provider."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.router import RouterBridge, classify, research_topic, RESEARCH, OPEN_LOCAL, GOVERNED, ORDINARY

U = lambda t: {"role": "user", "content": t}


def body(text, model=MODEL_ALIAS):
    return json.dumps({"model": model, "messages": [U(text)], "stream": False}).encode()


class ClassifyTests(unittest.TestCase):
    def test_fixed_phrase_any_case_outer_spaces(self):
        for text in ("research alpha", "Research Alpha ", "  RESEARCH alpha", "research cognitive decline screening",
                     "research alpha.", "research  alpha"):
            self.assertEqual(classify(text), (RESEARCH, "fixed-research-phrase"), text)

    def test_topic_key_follows_decision_r9(self):
        self.assertEqual(research_topic("Research Alpha "), "alpha")
        self.assertEqual(research_topic("research Cognitive   Decline Screening."), "cognitive decline screening")
        self.assertNotEqual(research_topic("research cognitive decline tests"), research_topic("research cognitive decline screening"))

    def test_free_text_mentioning_research_stays_open_local(self):
        for text in ("can you research alpha", "research", "research ", "research:alpha", "researching alpha",
                     "I did some research alpha yesterday", "please research alpha", "research\talpha"):
            self.assertEqual(classify(text)[0], OPEN_LOCAL, text)

    def test_other_rules_unchanged(self):
        self.assertEqual(classify("meeting planning revision 1"), (GOVERNED, "exact-meeting-command"))
        self.assertEqual(classify("summarise meeting planning"), (GOVERNED, "fixed-meeting-phrase"))
        self.assertEqual(classify("2+2")[0], ORDINARY)


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.log = Path(self.tmp.name) / "decisions.jsonl"
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        self.coordinator = coordinator

    def send(self, text, principal="alice", model=MODEL_ALIAS):
        router = RouterBridge(self.coordinator, principal=principal, response_mode="json", log_path=self.log,
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL})
        _, _, wire = router.handle("POST", "/v1/chat/completions", body(text, model))
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def decisions(self):
        return [json.loads(x) for x in self.log.read_text(encoding="utf8").splitlines()]

    def test_without_a_research_lane_nothing_is_read(self):
        text, state = self.send("research alpha")
        self.assertEqual((state["lane"], state["reason"]), (RESEARCH, "LANE_NOT_ENABLED_RESEARCH"))
        self.assertEqual([(d["lane"], d["rule"]) for d in self.decisions()], [(RESEARCH, "fixed-research-phrase")])

    def test_permission_first(self):
        _, state = self.send("research alpha", principal="bob")
        self.assertEqual(state["reason"], "DENIED")
        self.assertEqual(self.decisions(), [dict(self.decisions()[0], lane="DENIED", rule="permission")])
        self.assertNotIn("sha256", self.decisions()[0])

    def test_model_name_checked_before_routing(self):
        for model in ("skarva-meeting-v1", "gpt-4o"):
            text, state = self.send("research alpha", model=model)
            self.assertEqual(state["reason"], "MODEL_NAME_RETIRED")
            self.assertTrue(text.startswith("Blocked: MODEL_NAME_RETIRED"))
        self.assertEqual({(d["lane"], d["rule"]) for d in self.decisions()}, {("REFUSED", "model-name-retired")})

    def test_log_stores_hash_and_length_only(self):
        self.send("research Zebra Topic")
        raw = self.log.read_text(encoding="utf8")
        self.assertNotIn("zebra", raw.lower())
        # 1 Dec: routing policy adds task, setting and why (fixed short codes, never request text).
        self.assertEqual(set(self.decisions()[0]), {"time", "lane", "rule", "sha256", "bytes", "task", "setting", "why"})
        self.assertEqual((self.decisions()[0]["task"], self.decisions()[0]["setting"]), ("research", "ask_first"))


if __name__ == "__main__":
    unittest.main()
