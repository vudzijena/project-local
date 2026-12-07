"""Escalation offer (Item 7, 27 Nov). When the open-local answer says "I don't know", Skarva offers the
external lane: marker check first, allowance shown, one-time code. "yes <code>" sends ONLY the original
question. Fake Ollama exchange and in-process fake provider: no model, socket or real provider."""
from datetime import datetime, timedelta, timezone
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.open_local import OpenLocalLane, MODEL
from src.project_local.router import RouterBridge, classify, GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)
QUESTION = "Who won the 2031 chess olympiad?"
U = lambda t: {"role": "user", "content": t}
A = lambda t: {"role": "assistant", "content": t}
S = lambda t: {"role": "system", "content": t}


def body(*messages):
    return json.dumps({"model": MODEL_ALIAS, "messages": list(messages), "stream": False}).encode()


class SpyProvider(FakeProvider):
    def __init__(self):
        super().__init__(); self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt); return super().__call__(prompt)


class Base(unittest.TestCase):
    local_reply = "I don't know."

    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.now = NOW
        self.exchange = Mock(side_effect=lambda *a, **k: ({"model": MODEL, "response": self.local_reply, "done": True}, {}))
        self.open_lane = OpenLocalLane(self.tmp.name, exchange=self.exchange, clock=lambda: self.now)
        self.open_lane.grant(30, 100, (NOW + timedelta(days=1)).isoformat())
        self.provider = SpyProvider()
        self.lane = ExternalLane(self.tmp.name, provider=self.provider, clock=lambda: self.now)
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        self.router = RouterBridge(coordinator, principal="alice", response_mode="json",
                                   enabled={GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL},
                                   open_lane=self.open_lane, external_lane=self.lane)

    def grant(self, hour=5, day=10):
        self.lane.grant(hour, day, (self.now + timedelta(hours=4)).isoformat())

    def send(self, *messages, router=None):
        _, _, wire = (router or self.router).handle("POST", "/v1/chat/completions", body(*messages))
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def offer(self, *history, question=QUESTION):
        text, state = self.send(*history, U(question))
        self.assertEqual((state["lane"], state["status"], state["escalation"]), (OPEN_LOCAL, "confirmation_required", "offered"))
        return text, text.split("\n\nyes ")[1].split("\n")[0]


class OfferTests(Base):
    def test_unknown_answer_offers_external_with_allowance_and_code_but_sends_nothing(self):
        self.grant(hour=5, day=10)
        text, code = self.offer(S("workspace prompt"))
        self.assertTrue(text.startswith("UNCHECKED LOCAL ANSWER"))
        self.assertIn("I don't know", text)
        self.assertIn("Allowance left: 5 this hour, 10 today.", text)
        self.assertIn("Nothing has been sent", text)
        self.assertEqual(len(code), 6)
        self.assertNotIn("confidential", text.lower())   # the offer must not trip the marker on "yes"
        self.assertEqual((self.provider.calls, self.exchange.call_count), (0, 1))
        self.assertEqual(self.lane._pending()[code]["kind"], "offer")

    def test_yes_sends_only_the_original_question_once(self):
        self.grant()
        doc = S("Material: pinned planning notes, room 4B, budget 900")
        offer, code = self.offer(doc, U("hello"), A("hi"))
        conversation = (doc, U("hello"), A("hi"), U(QUESTION), A(offer), U("yes " + code))
        text, state = self.send(*conversation)
        self.assertEqual((state["lane"], state["status"]), (EXTERNAL, "unchecked"))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        self.assertEqual(self.provider.prompts, [QUESTION])          # no history, no document, no prompt
        text, state = self.send(*conversation)                       # resend / regenerate
        self.assertEqual(state["reason"], "EXTERNAL_CODE_USED")
        self.assertEqual((self.provider.calls, self.exchange.call_count), (1, 1))

    def test_lowercase_yes_works(self):
        self.grant()
        offer, code = self.offer()
        _, state = self.send(U(QUESTION), A(offer), U("  Yes " + code.lower() + " "))
        self.assertEqual(state["status"], "unchecked"); self.assertEqual(self.provider.calls, 1)

    def test_changed_question_is_refused(self):
        self.grant()
        offer, code = self.offer()
        _, state = self.send(U(QUESTION + " And my address?"), A(offer), U("yes " + code))
        self.assertEqual(state["reason"], "EXTERNAL_CODE_REQUEST_MISMATCH")
        self.assertEqual(self.provider.calls, 0)

    def test_expired_code_is_refused(self):
        self.grant()
        offer, code = self.offer()
        self.now = NOW + timedelta(minutes=11)
        _, state = self.send(U(QUESTION), A(offer), U("yes " + code))
        self.assertEqual(state["reason"], "EXTERNAL_CODE_EXPIRED")
        self.assertEqual(self.provider.calls, 0)

    def test_known_answer_gets_no_offer(self):
        self.local_reply = "Paris."
        self.grant()
        text, state = self.send(U("What is the capital of France?"))
        self.assertEqual(state["status"], "unchecked"); self.assertNotIn("escalation", state)
        self.assertNotIn("yes ", text); self.assertEqual(self.lane._pending(), {})


class OfferLayoutTests(Base):
    """Change (d), 30 Nov 2026 (owner decision): the line the user must type, exactly "yes <code>", on its own
    line with a blank line before and after."""

    def test_yes_line_stands_alone_with_blank_lines_around_it(self):
        self.grant()
        text, code = self.offer()
        self.assertEqual(text.count("\n\nyes " + code + "\n\n"), 1)
        lines = text.split("\n")
        self.assertEqual([line for line in lines if code in line], ["yes " + code])   # code nowhere else
        i = lines.index("yes " + code)
        self.assertEqual((lines[i - 1], lines[i + 1]), ("", ""))
        self.assertRegex(code, r"^[A-Za-z0-9]{6}$")

    def test_rest_of_the_offer_is_unchanged(self):
        self.grant(hour=5, day=10)
        text, _ = self.offer()
        for part in ("Nothing has been sent.", "Marker check passed", "Would send ONLY your question: ",
                     " bytes. Not sent: earlier messages, documents, workspace prompt.",
                     "Allowance left: 5 this hour, 10 today.", "valid 10 minutes, single use",
                     "reply with exactly this line:", "Any other reply sends nothing."):
            self.assertIn(part, text)
        self.assertNotIn("sha256", text)           # 7 Dec: no hash in the offer (AnythingLLM sends it back; tripwire)
        self.assertTrue(text.endswith("\n\nAny other reply sends nothing."))

    def test_copying_the_line_as_the_next_message_sends_once(self):
        self.grant()
        offer, code = self.offer()
        line = [x for x in offer.split("\n") if x.startswith("yes ")][0]
        _, state = self.send(U(QUESTION), A(offer), U(line))
        self.assertEqual((state["lane"], state["status"]), (EXTERNAL, "unchecked"))
        self.assertEqual(self.provider.calls, 1)

    def test_not_offered_case_shows_no_yes_line(self):
        self.grant()
        text, state = self.send(S("CONFIDENTIAL"), U(QUESTION))
        self.assertEqual(state["escalation"], "not_offered")
        self.assertFalse([x for x in text.split("\n") if x.startswith("yes ")])


class MarkerAndAllowanceTests(Base):
    def test_marker_anywhere_blocks_the_offer_before_allowance(self):
        self.grant()
        for history in ((S("Context: patient file CONFIDENTIAL"),), (U("this is confidential"), A("ok"))):
            with patch.object(self.lane, "_allowance_left", side_effect=AssertionError("ADMISSION BEFORE MARKER")):
                text, state = self.send(*history, U(QUESTION))
            self.assertEqual((state["escalation"], state["reason"]), ("not_offered", "EXTERNAL_CONFIDENTIAL"))
            self.assertIn("Nothing sent", text); self.assertNotIn("yes ", text)
        self.assertEqual((self.provider.calls, self.lane._pending()), (0, {}))

    def test_marker_in_the_question_blocks_the_offer(self):
        self.grant()
        _, state = self.send(U("Confidential: who won the 2031 olympiad?"))
        self.assertEqual(state["reason"], "EXTERNAL_CONFIDENTIAL")

    def test_no_or_zero_allowance_means_no_offer(self):
        _, state = self.send(U(QUESTION))
        self.assertEqual(state["reason"], "EXTERNAL_ALLOWANCE_REQUIRED")
        self.grant(hour=0, day=0)
        _, state = self.send(U(QUESTION))
        self.assertEqual(state["reason"], "EXTERNAL_ALLOWANCE_ZERO")
        self.assertEqual((self.provider.calls, self.lane._pending()), (0, {}))

    def test_used_allowance_is_shown_and_enforced(self):
        self.grant(hour=1, day=10)
        offer, code = self.offer()
        self.send(U(QUESTION), A(offer), U("yes " + code))
        _, state = self.send(U(QUESTION))
        self.assertEqual(state["reason"], "EXTERNAL_ALLOWANCE_HOURLY_LIMIT")
        self.assertEqual(self.provider.calls, 1)


class RoutingTests(Base):
    def test_classify_yes_code(self):
        self.assertEqual(classify("yes ABC234"), (EXTERNAL, "external-yes"))
        self.assertEqual(classify("yes please")[0], EXTERNAL)        # 6 letters: resolved by the router
        self.assertEqual(classify("yes, thanks a lot")[0], OPEN_LOCAL)

    def test_yes_without_an_issued_code_stays_open_local(self):
        self.grant(); self.local_reply = "You're welcome."
        for text in ("yes please", "yes ABC234"):
            _, state = self.send(U(text))
            self.assertEqual(state["lane"], OPEN_LOCAL)
        self.assertEqual(self.provider.calls, 0)

    def test_external_prefix_still_works_as_test_trigger(self):
        self.grant()
        text, state = self.send(U("external: " + QUESTION))
        self.assertEqual(state["status"], "confirmation_required")
        code = text.split("confirm ")[-1].split()[0]
        _, state = self.send(U("external: " + QUESTION), A(text), U("confirm " + code))
        self.assertEqual(state["status"], "unchecked")
        self.assertEqual(self.provider.prompts, [QUESTION])

    def test_without_external_lane_behaviour_is_unchanged(self):     # Production configuration
        router = RouterBridge(Mock(), principal="alice", response_mode="json",
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL}, open_lane=self.open_lane)
        text, state = self.send(U(QUESTION), router=router)
        self.assertIn("Checked or external answers are not enabled yet.", text)
        self.assertNotIn("escalation", state)
        self.local_reply = "Sure."
        _, state = self.send(U("yes ABC234"), router=router)
        self.assertEqual(state["lane"], OPEN_LOCAL)
        self.assertEqual(self.provider.calls, 0)


if __name__ == "__main__":
    unittest.main()
