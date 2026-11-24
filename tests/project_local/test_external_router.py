"""Router + external lane (Item 7). Fake coordinator, in-process fake provider: no model, socket or store."""
from datetime import datetime, timedelta, timezone
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.router import RouterBridge, classify, GOVERNED, EXTERNAL, OPEN_LOCAL

NOW = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)
Q = "external: What is the boiling point of water at sea level?"


def body(*messages):
    return json.dumps({"model": MODEL_ALIAS, "messages": list(messages), "stream": False}).encode()


U = lambda t: {"role": "user", "content": t}
A = lambda t: {"role": "assistant", "content": t}
S = lambda t: {"role": "system", "content": t}


class ClassifyConfirmTests(unittest.TestCase):
    def test_confirm_code_goes_to_external(self):
        self.assertEqual(classify("confirm ABC234"), (EXTERNAL, "external-confirm"))
        self.assertEqual(classify("  Confirm abc234 ")[0], EXTERNAL)
        self.assertEqual(classify("confirm the meeting time")[0], OPEN_LOCAL)
        self.assertEqual(classify("confirm ABC2345")[0], OPEN_LOCAL)


class RouterExternalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.fake = FakeProvider()
        self.lane = ExternalLane(self.tmp.name, provider=self.fake, clock=lambda: NOW)
        self.lane.grant(5, 10, (NOW + timedelta(hours=4)).isoformat())
        self.open_lane = Mock(); self.open_lane.answer.side_effect = AssertionError("OPEN-LOCAL MUST NOT BE USED")
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        self.router = RouterBridge(coordinator, principal="alice", response_mode="json",
                                   enabled={GOVERNED, EXTERNAL, OPEN_LOCAL}, open_lane=self.open_lane, external_lane=self.lane)

    def send(self, *messages):
        _, _, wire = self.router.handle("POST", "/v1/chat/completions", body(*messages))
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def ask(self):
        text, state = self.send(S("default prompt"), U(Q))
        self.assertEqual(state["status"], "confirmation_required")
        return text, text.split("confirm ")[-1].split()[0]

    def test_full_flow_sends_once_and_resend_is_refused(self):
        prompt, code = self.ask()
        self.assertEqual(self.fake.calls, 0)
        conversation = (S("default prompt"), U(Q), A(prompt), U("confirm " + code))
        text, state = self.send(*conversation)
        self.assertEqual(state["status"], "unchecked")
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        text, state = self.send(*conversation)                      # front-end resend / regenerate
        self.assertEqual((state["status"], state["reason"]), ("blocked", "EXTERNAL_CODE_USED"))
        self.assertEqual(self.fake.calls, 1)
        self.open_lane.answer.assert_not_called()

    def test_marker_in_system_or_earlier_message_blocks_through_router(self):
        for messages in ((S("Context: plan CONFIDENTIAL"), U(Q)),
                         (U("this is confidential"), A("ok"), U(Q))):
            text, state = self.send(*messages)
            self.assertEqual(state["reason"], "EXTERNAL_CONFIDENTIAL")
            self.assertIn("Nothing sent", text)
        self.assertEqual((self.fake.calls, self.lane._pending()), (0, {}))

    def test_without_external_lane_confirm_is_not_enabled(self):
        router = RouterBridge(Mock(), principal="alice", response_mode="json", enabled={GOVERNED})
        _, _, wire = router.handle("POST", "/v1/chat/completions", body(U("confirm ABC234")))
        self.assertEqual(json.loads(wire)["skarva"]["reason"], "LANE_NOT_ENABLED_EXTERNAL")
