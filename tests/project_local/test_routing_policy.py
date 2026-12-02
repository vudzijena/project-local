"""Owner-edited routing policy (1 Dec 2026, David's task): state-local/routing-policy.json, one setting per task
(summary, math, general_question, research): local_only | ask_first | external. Fixed code, no AI deciding.
Each flip must change the route; the confidential marker always keeps the request local; a missing or broken file
means local_only for everything. Fake Ollama exchange, Mock coordinator and in-process fake provider: no model,
socket or real provider."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.app import Blocked
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.open_local import OpenLocalLane, MODEL
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL, RESEARCH
from src.project_local import research as r
from src.project_local import routing_policy as rp

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
U = lambda t: {"role": "user", "content": t}
A = lambda t: {"role": "assistant", "content": t}
S = lambda t: {"role": "system", "content": t}
GOOD = {"summary": "local_only", "math": "local_only", "general_question": "ask_first", "research": "ask_first"}
ARTIFACT = "```json\n{\"facts\": \"LOCAL GOVERNED SUMMARY\"}\n```\n"


def policy(**changes):
    return dict(GOOD, **changes)


class SpyProvider(FakeProvider):
    def __init__(self):
        super().__init__(); self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt); return super().__call__(prompt)


class PolicyFileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "routing-policy.json"

    def load(self, data=None):
        if data is not None:
            self.path.write_bytes(data if isinstance(data, bytes) else data.encode("utf8"))
        return rp.load_policy(self.tmp.name)

    def test_missing_file_is_local_only_for_everything(self):
        self.assertEqual(self.load(), (rp.ALL_LOCAL, "missing"))
        self.assertEqual(set(rp.ALL_LOCAL.values()), {"local_only"})
        self.assertEqual(set(rp.ALL_LOCAL), {"summary", "math", "general_question", "research"})

    def test_good_file_is_used_as_written(self):
        value = {"summary": "external", "math": "ask_first", "general_question": "local_only", "research": "external"}
        self.assertEqual(self.load(json.dumps(value)), (value, "loaded"))

    def test_byte_order_mark_from_powershell_or_notepad_is_accepted(self):
        self.assertEqual(self.load(b"\xef\xbb\xbf" + json.dumps(GOOD).encode()), (GOOD, "loaded"))

    def test_every_broken_file_is_local_only_for_everything(self):
        cases = {
            "": "broken:POLICY_NOT_JSON",
            "{summary: external}": "broken:POLICY_NOT_JSON",
            "[]": "broken:POLICY_NOT_OBJECT",
            json.dumps({k: v for k, v in GOOD.items() if k != "math"}): "broken:POLICY_KEYS",            # missing key
            json.dumps(dict(GOOD, translation="external")): "broken:POLICY_KEYS",                     # extra key
            json.dumps({("general question" if k == "general_question" else k): v for k, v in GOOD.items()}): "broken:POLICY_KEYS",
            json.dumps(dict(GOOD, math="External")): "broken:POLICY_SETTING",                         # capital letter
            json.dumps(dict(GOOD, summary="cloud")): "broken:POLICY_SETTING",
            json.dumps(dict(GOOD, research=None)): "broken:POLICY_SETTING",
            '{"summary": "external", "summary": "local_only", "math": "local_only", "general_question": "ask_first", "research": "ask_first"}': "broken:POLICY_NOT_JSON",
            json.dumps(dict(GOOD)) + " " * 5000: "broken:POLICY_SIZE",
        }
        for data, status in cases.items():
            with self.subTest(data=data[:60]):
                self.assertEqual(self.load(data), (rp.ALL_LOCAL, status))

    def test_one_bad_entry_does_not_leave_the_good_entries_in_force(self):
        policy_, status = self.load(json.dumps(dict(GOOD, summary="external", math="banana")))
        self.assertEqual((policy_["summary"], status), ("local_only", "broken:POLICY_SETTING"))

    def test_marker_and_lane_off_rules(self):
        self.assertEqual(rp.effective(policy(math="external"), "math", marker=True, external_running=True),
                         ("local_only", "confidential-marker"))
        self.assertEqual(rp.effective(policy(math="external"), "math", marker=False, external_running=False),
                         ("local_only", "external-lane-off"))
        self.assertEqual(rp.effective(policy(math="external"), "math", marker=False, external_running=True),
                         ("external", "policy"))
        self.assertEqual(rp.effective(policy(), None, marker=False, external_running=True), ("local_only", "no-task"))


class Base(unittest.TestCase):
    local_reply = "Paris is the capital of France."

    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.now = NOW
        clock = lambda: self.now
        self.exchange = Mock(side_effect=lambda *a, **k: ({"model": MODEL, "response": self.local_reply, "done": True}, {}))
        self.open_lane = OpenLocalLane(self.root, exchange=self.exchange, clock=clock)
        self.open_lane.grant(30, 100, (NOW + timedelta(days=1)).isoformat())
        self.provider = SpyProvider()
        self.lane = ExternalLane(self.root, provider=self.provider, clock=clock)
        self.lane.grant(5, 10, (NOW + timedelta(hours=4)).isoformat())
        self.store = r.ResearchStore(self.root, clock=clock)
        self.coordinator = Mock()
        self.coordinator.latest_revision.return_value = 2
        self.coordinator.approved_result.return_value = False
        self.coordinator.request.return_value = {"artifact": ARTIFACT, "id": "a" * 32, "status": "draft",
                                                 "artifact_sha256": hashlib.sha256(ARTIFACT.encode()).hexdigest(),
                                                 "mode": "local-ollama", "action_dispatches": 1, "measurement": "m",
                                                 "dispatches": 1, "responses": 1}
        self.log = self.root / "decisions.jsonl"

    def router(self, policy_=None, external=True):
        ext = self.lane if external else None
        return RouterBridge(self.coordinator, principal="alice", response_mode="json", log_path=self.log,
                            enabled={GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH} | ({EXTERNAL} if external else set()),
                            open_lane=self.open_lane, external_lane=ext,
                            research_lane=r.ResearchLane(self.store, external_lane=ext),
                            policy=rp.ALL_LOCAL if policy_ is None else policy_)

    def send(self, policy_, *messages, external=True):
        body = json.dumps({"model": MODEL_ALIAS, "messages": list(messages), "stream": False}).encode()
        _, _, wire = self.router(policy_, external).handle("POST", "/v1/chat/completions", body)
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def outside_calls(self):
        return self.lane.dispatched()

    def decisions(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf8").splitlines()]


class FlipTests(Base):
    """David's four required flips. Each pair: same request, only the policy setting changes."""

    def test_summary_external_vs_summary_local_only(self):
        text, state = self.send(policy(summary="local_only"), U("summarise meeting planning"))
        self.assertEqual((text, state["status"]), (ARTIFACT, "draft"))           # governed local workflow
        self.assertEqual((self.coordinator.request.call_count, self.outside_calls()), (1, 0))

        text, state = self.send(policy(summary="external"), U("summarise meeting planning"))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        self.assertEqual((state["lane"], state["status"], state["policy"]["setting"]), (EXTERNAL, "unchecked", "external"))
        self.assertEqual((self.coordinator.request.call_count, self.outside_calls()), (1, 1))   # no new local run
        self.assertEqual(self.provider.prompts, ["summarise meeting planning"])   # typed text only, no meeting source
        self.assertEqual([(d["task"], d["setting"]) for d in self.decisions()],
                         [("summary", "local_only"), ("summary", "external")])

    def test_math_external_vs_calculator(self):
        text, state = self.send(policy(math="local_only"), U("2+3"))
        self.assertEqual((state["status"], state["lane"]), ("calculated", ORDINARY))
        self.assertIn("= 5", text)
        self.assertEqual(self.outside_calls(), 0)

        text, state = self.send(policy(math="external"), U("2+3"))
        self.assertEqual((state["status"], state["lane"]), ("unchecked", EXTERNAL))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        self.assertNotIn("= 5", text)
        self.assertEqual((self.outside_calls(), self.provider.prompts, self.exchange.call_count), (1, ["2+3"], 0))

    def test_general_question_ask_first_vs_local_only(self):
        self.local_reply = "I don't know."
        q = "Who won the 2031 chess olympiad?"
        text, state = self.send(policy(general_question="ask_first"), U(q))
        self.assertEqual((state["status"], state["escalation"]), ("confirmation_required", "offered"))
        self.assertIn("\n\nyes ", text)
        self.assertEqual((self.exchange.call_count, self.outside_calls(), len(self.lane._pending())), (1, 0, 1))

        text, state = self.send(policy(general_question="local_only"), U(q))
        self.assertEqual((state["status"], state["lane"]), ("unchecked", OPEN_LOCAL))
        self.assertTrue(text.startswith("UNCHECKED LOCAL ANSWER"))
        self.assertNotIn("yes ", text)
        self.assertNotIn("escalation", state)
        self.assertEqual((self.exchange.call_count, self.outside_calls(), len(self.lane._pending())), (2, 0, 1))  # no new code

    def test_confidential_with_external_setting_stays_local_with_zero_outside_calls(self):
        everything_external = {t: "external" for t in rp.TASKS}
        cases = [
            ("general", [U("What is the confidential budget for patient Nora?")], "unchecked", OPEN_LOCAL),
            ("general, marker only in a pinned document", [S("CONFIDENTIAL notes"), U("Capital of France?")], "unchecked", OPEN_LOCAL),
            ("math", [S("confidential workspace"), U("2+3")], "calculated", ORDINARY),
            ("summary", [S("confidential workspace"), U("summarise meeting planning")], "draft", None),
        ]
        for name, messages, status, lane in cases:
            with self.subTest(name):
                text, state = self.send(everything_external, *messages)
                self.assertEqual(state["status"], status)
                if lane:
                    self.assertEqual(state["lane"], lane)
                self.assertNotIn("EXTERNAL ANSWER", text)
        self.assertEqual((self.outside_calls(), self.provider.calls), (0, 0))
        self.assertEqual(self.lane._pending(), {})                        # no code issued either
        self.assertTrue(all(d["setting"] == "local_only" and d["why"] == "confidential-marker" for d in self.decisions()))
        self.assertFalse(any(c.get("dispatched") for c in self.lane.calls()))

    def test_confidential_research_with_external_setting_is_not_sent(self):
        text, state = self.send({t: "external" for t in rp.TASKS}, S("confidential"), U("research delta"))
        self.assertEqual((state["status"], state["reason"]), ("blocked", "EXTERNAL_CONFIDENTIAL"))  # wording as R7
        self.assertEqual((state["policy"]["setting"], state["policy"]["why"]), ("local_only", "confidential-marker"))
        self.assertIn("nothing sent", text)
        self.assertEqual((self.outside_calls(), self.store.records(), self.lane._pending()), (0, [], {}))


class OtherRouteTests(Base):
    def test_missing_policy_in_the_runner_means_local_only_everywhere(self):
        self.local_reply = "I don't know."
        policy_, status = rp.load_policy(self.root)
        self.assertEqual(status, "missing")
        self.assertEqual(self.send(policy_, U("2+3"))[1]["status"], "calculated")
        self.assertEqual(self.send(policy_, U("summarise meeting planning"))[1]["status"], "draft")
        text, state = self.send(policy_, U("Who won the 2031 chess olympiad?"))
        self.assertEqual((state["status"], "yes " in text), ("unchecked", False))
        self.assertEqual(self.send(policy_, U("research delta"))[1]["status"], "local_only")
        self.assertEqual(self.send(policy_, U("external: capital of France?"))[1]["reason"], "ROUTING_POLICY_LOCAL_ONLY")
        self.assertEqual(self.outside_calls(), 0)

    def test_owner_edit_applies_to_the_next_request(self):
        path = self.root / "routing-policy.json"
        path.write_text(json.dumps(policy(math="external")), encoding="utf8")
        self.assertEqual(self.send(rp.load_policy(self.root)[0], U("2+3"))[1]["lane"], EXTERNAL)
        path.write_text(json.dumps(policy(math="local_only")), encoding="utf8")
        self.assertEqual(self.send(rp.load_policy(self.root)[0], U("2+3"))[1]["lane"], ORDINARY)
        path.write_text("not json", encoding="utf8")
        self.assertEqual(self.send(rp.load_policy(self.root)[0], U("2+3"))[1]["lane"], ORDINARY)
        self.assertEqual(self.outside_calls(), 1)

    def test_general_question_external_skips_the_local_model(self):
        text, state = self.send(policy(general_question="external"), S("pinned doc"), U("Capital of France?"))
        self.assertEqual((state["lane"], self.exchange.call_count, self.provider.prompts), (EXTERNAL, 0, ["Capital of France?"]))

    def test_external_setting_without_the_external_lane_stays_local(self):
        text, state = self.send({t: "external" for t in rp.TASKS}, U("2+3"), external=False)
        self.assertEqual(state["status"], "calculated")
        self.assertEqual(self.decisions()[-1]["why"], "external-lane-off")
        self.assertEqual(self.outside_calls(), 0)

    def test_yes_code_is_refused_after_the_owner_sets_local_only(self):
        self.local_reply = "I don't know."
        q = "Who won the 2031 chess olympiad?"
        offer, state = self.send(policy(general_question="ask_first"), U(q))
        code = offer.split("\n\nyes ")[1].split("\n")[0]
        text, state = self.send(policy(general_question="local_only"), U(q), A(offer), U("yes " + code))
        self.assertEqual(state["reason"], "ROUTING_POLICY_LOCAL_ONLY")
        self.assertEqual(self.outside_calls(), 0)
        text, state = self.send(policy(general_question="ask_first"), U(q), A(offer), U("yes " + code))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER"))       # the code was not used up by the refusal
        self.assertEqual((self.outside_calls(), self.provider.prompts), (1, [q]))

    def test_math_ask_first_offers_only_when_the_calculator_cannot_answer(self):
        text, state = self.send(policy(math="ask_first"), U("2+3"))
        self.assertEqual(state["status"], "calculated")
        text, state = self.send(policy(math="ask_first"), U("1/0"))
        self.assertEqual((state["lane"], state["status"]), (ORDINARY, "confirmation_required"))
        self.assertIn("CALC_DIVISION_BY_ZERO", text)
        code = text.split("\n\nyes ")[1].split("\n")[0]
        self.assertEqual(self.lane.code_task(code), "math")
        self.assertEqual(self.outside_calls(), 0)

    def test_summary_ask_first_offers_only_when_the_meeting_workflow_cannot_answer(self):
        text, state = self.send(policy(summary="ask_first"), U("summarise meeting planning"))
        self.assertEqual(state["status"], "draft")
        self.coordinator.latest_revision.side_effect = Blocked("SOURCE_NOT_REGISTERED", code="SOURCE_NOT_REGISTERED")
        text, state = self.send(policy(summary="ask_first"), U("summarise meeting gardening"))
        self.assertEqual((state["lane"], state["status"]), (GOVERNED, "confirmation_required"))
        self.assertTrue(text.startswith("Blocked: SOURCE_NOT_REGISTERED"))
        code = text.split("\n\nyes ")[1].split("\n")[0]
        text, state = self.send(policy(summary="ask_first"), U("summarise meeting gardening"), A(text), U("yes " + code))
        self.assertEqual((self.outside_calls(), self.provider.prompts), (1, ["summarise meeting gardening"]))

    def test_research_three_settings(self):
        rec, _ = self.store.save_draft({"topic_key": "alpha", "topic_text": "alpha", "data_class": "fictional",
                                        "researched_on": "2026-11-01", "search_from": "2026-01-01", "search_to": "2026-10-31",
                                        "sources": [{"title": "Fictional", "source_date": "2026-10-01", "accessed": "2026-11-01",
                                                     "passage": "A.", "passage_sha256": hashlib.sha256(b"A.").hexdigest()}],
                                        "findings": ["A."], "contradictions": "", "limits": "Fictional.", "confidence": "low"},
                                       lane="test")
        r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha"], "90")
        for setting in rp.SETTINGS:                                           # approved reuse first, every setting
            self.assertEqual(self.send(policy(research=setting), U("research alpha"))[1]["status"], "reused")
        text, state = self.send(policy(research="local_only"), U("research delta"))
        self.assertEqual((state["status"], "yes " in text), ("local_only", False))
        text, state = self.send(policy(research="ask_first"), U("research delta"))
        self.assertEqual(state["status"], "confirmation_required")
        self.assertEqual(self.outside_calls(), 0)
        text, state = self.send(policy(research="external"), U("research delta"))
        self.assertEqual(state["status"], "draft_saved")
        self.assertEqual((self.outside_calls(), self.provider.prompts), (1, ["Research this topic: delta"]))
        self.assertEqual(self.store.get(state["record_id"])["status"], "draft")   # not reused until approved

    def test_blocked_meeting_reply_is_read_in_streaming_mode_too(self):
        from src.project_local.anythingllm_bridge import Bridge
        self.coordinator.latest_revision.side_effect = Blocked("SOURCE_NOT_REGISTERED", code="SOURCE_NOT_REGISTERED")
        body = json.dumps({"model": MODEL_ALIAS, "messages": [U("summarise meeting gardening")], "stream": True}).encode()
        wire = Bridge(self.coordinator, principal="alice", response_mode="sse").handle("POST", "/v1/chat/completions", body)
        content, state = RouterBridge._bridge_state(wire)
        self.assertEqual((state["status"], state["reason"]), ("blocked", "SOURCE_NOT_REGISTERED"))
        self.assertTrue(content.startswith("Blocked: SOURCE_NOT_REGISTERED"))

    def test_summary_external_reuses_an_approved_meeting_result_first(self):
        self.coordinator.approved_result.return_value = True
        self.coordinator.request.return_value = dict(self.coordinator.request.return_value, status="reused", action_dispatches=0)
        text, state = self.send(policy(summary="external"), U("summarise meeting planning"))
        self.assertEqual((text, state["status"]), (ARTIFACT, "reused"))
        self.assertEqual((self.outside_calls(), self.coordinator.request.call_count), (0, 1))
        self.coordinator.approved_result.assert_called_once_with("alice", "planning", 2)   # latest revision
        self.assertEqual({k: self.decisions()[-1][k] for k in ("task", "setting", "why")},
                         {"task": "summary", "setting": "external", "why": "approved-reuse"})

    def test_summary_external_goes_outside_when_there_is_no_approved_result(self):
        for checker in (Mock(return_value=False), Mock(side_effect=RuntimeError("store broken")), Mock(return_value="yes")):
            self.coordinator.approved_result = checker
            _, state = self.send(policy(summary="external"), U("meeting planning revision 2"))
            self.assertEqual(state["lane"], EXTERNAL)
        self.assertEqual((self.outside_calls(), self.coordinator.request.call_count), (3, 0))

    def test_local_only_note_names_the_routing_policy(self):
        self.local_reply = "I don't know."
        text, _ = self.send(policy(general_question="local_only"), U("Who won the 2031 chess olympiad?"))
        self.assertIn("The routing policy keeps this task local; nothing was offered or sent.", text)
        self.assertNotIn("not enabled yet", text)
        text, state = self.send({t: "external" for t in rp.TASKS}, U("What is the confidential budget?"))
        self.assertIn("The confidential marker keeps this request local; nothing was offered or sent.", text)
        self.assertNotIn("not enabled yet", text)
        self.local_reply = "Paris."
        text, _ = self.send(policy(general_question="local_only"), U("Capital of France?"))
        self.assertNotIn("(Skarva:", text)                                    # no note when the model answered
        self.assertEqual(self.outside_calls(), 0)

    def test_log_has_short_codes_only(self):
        self.send({t: "external" for t in rp.TASKS}, U("What is the zebra budget?"))
        raw = self.log.read_text(encoding="utf8")
        self.assertNotIn("zebra", raw.lower())
        self.assertEqual({k: self.decisions()[0][k] for k in ("task", "setting", "why")},
                         {"task": "general_question", "setting": "external", "why": "policy"})


if __name__ == "__main__":
    unittest.main()


class ApprovedMeetingReuseEndToEnd(unittest.TestCase):
    """Real Coordinator (SIMULATED wire, Development fake-tests folder): summary external reuses an approved result
    with no model call and no outside call; a draft or revoked result is not reused and the request goes outside."""

    def setUp(self):
        from tests.project_local import test_meeting_phrases as mp
        self.mp = mp
        parent = mp.c.DEVELOPMENT / "fake-tests"
        parent.mkdir(parents=True, exist_ok=True)
        tmp = TemporaryDirectory(prefix="SIMULATED-", dir=parent); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.now = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
        self.wire = mp.FakeWire()
        self.app = mp.c.Coordinator(self.root, exchange=self.wire, counter=mp.Counter(), clock=lambda: self.now)
        self.app.register("alice", "planning", 1, lambda: mp.TEXT.encode("utf8"), mp.RUBRIC,
                          synthetic_confirmation="Reviewed synthetic non-confidential input")
        self.app.approve_workflow("alice", mp.c.WORKFLOW_SHA, (self.now + timedelta(hours=1)).isoformat(),
                                  "I reviewed and approve this workflow")
        self.provider = SpyProvider()
        self.lane = ExternalLane(self.root / "ext", provider=self.provider, clock=lambda: self.now)
        self.lane.grant(5, 10, (self.now + timedelta(hours=4)).isoformat())
        self.identifier = mp.c.intent_identity("alice", "planning", 1)

    def send(self, setting):
        router = RouterBridge(self.app, principal="alice", response_mode="json",
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL}, open_lane=Mock(),
                              external_lane=self.lane, policy=policy(summary=setting))
        wire = router.handle("POST", "/v1/chat/completions", json.dumps(
            {"model": MODEL_ALIAS, "messages": [U("summarise meeting planning")], "stream": False}).encode())[2]
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def test_draft_then_approved_then_revoked(self):
        intent = self.app.intent_review("alice", "planning", 1)["request_id"]
        self.app.authorize("alice", intent, "planning", 1, (self.now + timedelta(minutes=29)).isoformat(),
                           self.mp.c.POLICY.get("authorize_confirmation", "Authorize one SIMULATED extraction"))
        _, state = self.send("local_only")                                   # one local model call -> draft
        self.assertEqual((state["status"], len(self.wire.requests)), ("draft", 1))
        self.assertFalse(self.app.approved_result("alice", "planning", 1))
        _, state = self.send("external")                                     # draft is not reused
        self.assertEqual((state["lane"], self.lane.dispatched()), (EXTERNAL, 1))

        review = self.app.review("alice", self.identifier)
        self.app.approve("alice", self.identifier, source_sha=review["source_sha256"], artifact_sha=review["artifact_sha256"],
                         context_sha=review["context_sha"], expires=(self.now + timedelta(minutes=45)).isoformat(),
                         confirmation=self.mp.c.CONFIRM_RESULT)
        self.assertTrue(self.app.approved_result("alice", "planning", 1))
        text, state = self.send("external")                                  # approved: reused, nothing outside
        self.assertEqual((state["status"], state["artifact_sha256"]), ("reused", review["artifact_sha256"]))
        self.assertEqual((len(self.wire.requests), self.lane.dispatched()), (1, 1))

        self.now += timedelta(hours=2)                                       # approvals expired: not reusable
        self.assertFalse(self.app.approved_result("alice", "planning", 1))
        self.now -= timedelta(hours=2)
        self.app.revoke("alice", self.identifier)
        self.assertFalse(self.app.approved_result("alice", "planning", 1))
        _, state = self.send("external")
        self.assertEqual((state["lane"], len(self.wire.requests), self.lane.dispatched()), (EXTERNAL, 1, 2))
        self.assertEqual(self.provider.prompts, ["summarise meeting planning"] * 2)
        with self.assertRaises(Blocked):
            self.app.approved_result("bob", "planning", 1)                   # permission first
