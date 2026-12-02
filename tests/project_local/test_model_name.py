"""Model name rename (30 Nov 2026, owner decision, change (a)). Only "skarva-v1" is accepted. The old name
"skarva-meeting-v1" and any other name are refused in EVERY lane with HTTP 200 "Blocked: MODEL_NAME_RETIRED ..."
naming skarva-v1. Permission is still checked first. Fakes only: no model, socket or real provider."""
from datetime import datetime, timedelta, timezone
import json
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import Bridge, MODEL_ALIAS, RETIRED_ALIAS
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.open_local import OpenLocalLane, MODEL
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
QUESTION = "Who won the 2031 chess olympiad?"
U = lambda t: {"role": "user", "content": t}
A = lambda t: {"role": "assistant", "content": t}
LANE_TEXTS = ["meeting planning revision 1", "2+3", "What is the capital city of Australia?",
              "external: What is 2 plus 2 in words?"]


def body(model, *messages, stream=False):
    return json.dumps({"model": model, "messages": list(messages), "stream": stream}).encode()


class Base(unittest.TestCase):
    local_reply = "Canberra."

    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.log = os.path.join(self.tmp.name, "decisions.jsonl")
        self.exchange = Mock(side_effect=lambda *a, **k: ({"model": MODEL, "response": self.local_reply, "done": True}, {}))
        self.open_lane = OpenLocalLane(self.tmp.name, exchange=self.exchange, clock=lambda: NOW)
        self.open_lane.grant(30, 100, (NOW + timedelta(days=1)).isoformat())
        self.provider = FakeProvider()
        self.lane = ExternalLane(self.tmp.name, provider=self.provider, clock=lambda: NOW)
        self.lane.grant(5, 10, (NOW + timedelta(hours=4)).isoformat())
        self.coordinator = Mock()
        self.coordinator.request.return_value = {"artifact": "ARTIFACT", "status": "approved", "id": "x",
                                                 "artifact_sha256": "h", "mode": "m", "action_dispatches": 0,
                                                 "measurement": None, "dispatches": 0, "responses": 0}

    def router(self, principal="alice", mode="json"):
        return RouterBridge(self.coordinator, principal=principal, response_mode=mode, log_path=self.log,
                            enabled={GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL},
                            open_lane=self.open_lane, external_lane=self.lane)

    def send(self, model, *messages, principal="alice"):
        status, kind, wire = self.router(principal).handle("POST", "/v1/chat/completions", body(model, *messages))
        value = json.loads(wire)
        return status, value["choices"][0]["message"]["content"], value["skarva"], value["model"]

    def counters(self):
        return self.coordinator.request.call_count, self.exchange.call_count, self.provider.calls

    def entries(self):
        with open(self.log, encoding="utf8") as f:
            return [json.loads(line) for line in f]


class NewNameTests(Base):
    def test_new_name_works_in_every_lane_and_replies_name_it(self):
        self.assertEqual(MODEL_ALIAS, "skarva-v1")
        lanes = []
        for text in LANE_TEXTS:
            status, content, state, model = self.send(MODEL_ALIAS, U(text))
            self.assertEqual((status, model), (200, "skarva-v1"))
            self.assertNotIn("MODEL_NAME_RETIRED", content)
            lanes.append(self.entries()[-1]["lane"])
        self.assertEqual(lanes, [GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL])
        self.assertEqual(self.counters(), (1, 1, 0))   # external: asks first, sends nothing


class RetiredNameTests(Base):
    def assert_refused(self, content, state, status, *, old=True):
        self.assertEqual(status, 200)
        self.assertTrue(content.startswith("Blocked: MODEL_NAME_RETIRED."), content)
        self.assertIn("skarva-v1", content)
        self.assertIn("Change the model name in AnythingLLM to skarva-v1", content)
        if old:
            self.assertIn("skarva-meeting-v1 was renamed to skarva-v1", content)
        self.assertEqual((state["status"], state["reason"]), ("blocked", "MODEL_NAME_RETIRED"))

    def test_old_name_is_refused_in_every_lane_with_no_calls(self):
        for text in LANE_TEXTS + ["summarise meeting planning", "yes ABC234", "confirm ABC234"]:
            with self.subTest(text=text):
                status, content, state, model = self.send(RETIRED_ALIAS, U(text))
                self.assert_refused(content, state, status)
                self.assertEqual(model, "skarva-v1")
                self.assertEqual(self.entries()[-1], {"lane": "REFUSED", "rule": "model-name-retired",
                                                      "time": self.entries()[-1]["time"]})
        self.assertEqual(self.counters(), (0, 0, 0))
        self.assertEqual(self.lane._pending(), {})

    def test_yes_code_with_old_name_is_refused_and_code_is_not_used(self):
        self.local_reply = "I don't know."
        _, offer, state, _ = self.send(MODEL_ALIAS, U(QUESTION))
        self.assertEqual(state["escalation"], "offered")
        code = next(iter(self.lane._pending()))
        conversation = (U(QUESTION), A(offer), U("yes " + code))
        status, content, state, _ = self.send(RETIRED_ALIAS, *conversation)
        self.assert_refused(content, state, status)
        self.assertEqual(self.provider.calls, 0)
        self.assertFalse(self.lane._pending()[code]["used"])
        _, _, state, _ = self.send(MODEL_ALIAS, *conversation)    # same code still works with the new name
        self.assertEqual((state["lane"], state["status"]), (EXTERNAL, "unchecked"))
        self.assertEqual(self.provider.calls, 1)

    def test_any_other_name_is_refused_without_echoing_it(self):
        for name in ("gpt-4o", "SKARVA-V1", "skarva-v1 ", "", 1):
            for text in ("2+3", "What is the capital city of Australia?"):
                with self.subTest(name=name, text=text):
                    status, content, state, _ = self.send(name, U(text))
                    self.assert_refused(content, state, status, old=False)
                    self.assertIn("the Skarva model names are skarva-v1 (confidential) and skarva-public (public)", content)
                    if name:
                        self.assertNotIn(str(name).strip(), content.replace("skarva-v1", ""))
        self.assertEqual(self.counters(), (0, 0, 0))

    def test_permission_is_checked_before_the_model_name(self):
        for name in (MODEL_ALIAS, RETIRED_ALIAS):
            status, content, state, _ = self.send(name, U("2+3"), principal="bob")
            self.assertEqual(status, 200)
            self.assertNotIn("MODEL_NAME_RETIRED", content); self.assertNotIn("skarva-", content)
            self.assertEqual(state["status"], "blocked")
        self.assertEqual({e["lane"] for e in self.entries()}, {"DENIED"})
        self.assertEqual(self.counters(), (0, 0, 0))

    def test_streaming_refusal_is_terminal_sse(self):
        _, kind, wire = self.router(mode="sse").handle("POST", "/v1/chat/completions",
                                                       body(RETIRED_ALIAS, U("2+3"), stream=True))
        self.assertEqual(kind, "text/event-stream")
        self.assertIn("MODEL_NAME_RETIRED", wire.decode()); self.assertTrue(wire.endswith(b"data: [DONE]\n\n"))

    def test_bridge_alone_also_names_skarva_v1(self):
        bridge = Bridge(self.coordinator, principal="alice")
        _, _, wire = bridge.handle("POST", "/v1/chat/completions", body(RETIRED_ALIAS, U("meeting planning revision 1")))
        value = json.loads(wire)
        self.assertIn("skarva-meeting-v1 was renamed to skarva-v1", value["choices"][0]["message"]["content"])
        self.assertEqual(value["skarva"]["reason"], "MODEL_NAME_RETIRED")
        self.coordinator.request.assert_not_called()

    def test_missing_model_field_keeps_the_bridge_error(self):
        _, _, wire = self.router().handle("POST", "/v1/chat/completions",
                                          json.dumps({"messages": [U("2+3")]}).encode())
        self.assertEqual(json.loads(wire)["skarva"]["reason"], "CONNECTOR_FIELDS_REQUIRED")
        self.assertEqual(self.entries()[-1]["lane"], "BRIDGE")


if __name__ == "__main__":
    unittest.main()
