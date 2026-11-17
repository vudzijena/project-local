"""Router Stage 1 checks. Fake coordinator only: no model, socket or store is contacted."""
import json
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.router import RouterBridge, classify, GOVERNED, EXTERNAL, ORDINARY, OPEN_LOCAL


def body(text, stream=False):
    return json.dumps({"model": MODEL_ALIAS, "messages": [{"role": "user", "content": text}], "stream": stream}).encode()


def reply(wire):
    return json.loads(wire)["choices"][0]["message"]["content"]


class ClassifyTests(unittest.TestCase):
    def test_exact_meeting_command_is_governed(self):
        self.assertEqual(classify("meeting planning revision 1"), (GOVERNED, "exact-meeting-command"))

    def test_strict_json_intent_is_governed(self):
        self.assertEqual(classify('{"workflow":"meeting-summary","source_id":"planning","revision":1}')[0], GOVERNED)

    def test_free_text_mentioning_command_is_not_governed(self):
        self.assertEqual(classify("please run meeting planning revision 1")[0], OPEN_LOCAL)
        self.assertEqual(classify("meeting planning revision 1 now")[0], OPEN_LOCAL)

    def test_external_prefix(self):
        self.assertEqual(classify("external: latest news")[0], EXTERNAL)
        self.assertEqual(classify("External: x")[0], EXTERNAL)

    def test_arithmetic_is_ordinary(self):
        self.assertEqual(classify("calc 2+2*3")[0], ORDINARY)
        self.assertEqual(classify("(4 + 5) / 3")[0], ORDINARY)

    def test_plain_number_and_questions_are_open_local(self):
        self.assertEqual(classify("42")[0], OPEN_LOCAL)
        self.assertEqual(classify("What is the capital of France?")[0], OPEN_LOCAL)

    def test_broken_json_is_open_local(self):
        self.assertEqual(classify("{not json")[0], OPEN_LOCAL)


class RouterBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.log = os.path.join(self.tmp.name, "decisions.jsonl")
        self.coordinator = Mock()
        self.coordinator.request.side_effect = AssertionError("COORDINATOR MUST NOT BE CALLED")

    def tearDown(self):
        self.tmp.cleanup()

    def router(self, principal="alice", mode="json"):
        return RouterBridge(self.coordinator, principal=principal, response_mode=mode, log_path=self.log)

    def entries(self):
        with open(self.log, encoding="utf8") as f:
            return [json.loads(line) for line in f]

    def test_unplugged_lanes_block_without_coordinator_call(self):
        for text, lane in [("calc 2+2*3", ORDINARY), ("What is the capital of France?", OPEN_LOCAL),
                           ("external: latest news", EXTERNAL), ("please run meeting planning revision 1", OPEN_LOCAL)]:
            status, kind, wire = self.router().handle("POST", "/v1/chat/completions", body(text))
            self.assertEqual((status, kind), (200, "application/json"))
            self.assertTrue(reply(wire).startswith("Blocked: LANE_NOT_ENABLED_" + lane))
        self.coordinator.request.assert_not_called()

    def test_denied_principal_never_decodes_content(self):
        status, _, wire = self.router(principal="bob").handle("POST", "/v1/chat/completions", object())
        self.assertIn("DENIED", wire.decode())
        self.assertEqual(self.entries(), [{"lane": "DENIED", "rule": "permission", "time": self.entries()[0]["time"]}])

    def test_governed_command_is_delegated_to_bridge(self):
        self.coordinator.request.side_effect = None
        self.coordinator.request.return_value = {"artifact": "ARTIFACT", "status": "draft", "id": "x", "artifact_sha256": "h",
                                                 "mode": "m", "action_dispatches": 0, "measurement": None,
                                                 "dispatches": 0, "responses": 0}
        status, _, wire = self.router().handle("POST", "/v1/chat/completions", body("meeting planning revision 1"))
        self.assertEqual(reply(wire), "ARTIFACT")
        self.assertEqual(self.coordinator.request.call_count, 1)

    def test_log_stores_hash_and_length_not_text(self):
        self.router().handle("POST", "/v1/chat/completions", body("What is the capital of France?"))
        with open(self.log, encoding="utf8") as f:
            raw = f.read()
        self.assertNotIn("France", raw)
        entry = self.entries()[0]
        self.assertEqual((entry["lane"], entry["bytes"], len(entry["sha256"])), (OPEN_LOCAL, 30, 64))

    def test_unparseable_body_is_delegated_to_bridge_errors(self):
        status, _, wire = self.router().handle("POST", "/v1/chat/completions", b"{not json")
        self.assertIn("Blocked:", wire.decode())
        self.assertNotIn("LANE_NOT_ENABLED", wire.decode())
        self.assertEqual(self.entries()[0]["lane"], "BRIDGE")
