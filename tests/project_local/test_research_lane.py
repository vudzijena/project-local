"""Research outcomes (step 4) through the router: reusable, stale, none/revoked/draft, confidential marker, external
lane off (Production), yes <code> -> exactly 1 fake call -> DRAFT. Fake Ollama exchange and in-process fake
provider: no model, socket or real provider."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.open_local import OpenLocalLane, MODEL
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL, RESEARCH
from src.project_local import research as r

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
U = lambda t: {"role": "user", "content": t}
A = lambda t: {"role": "assistant", "content": t}
S = lambda t: {"role": "system", "content": t}
ZEBRA = "ZEBRA-REVOKED-7731"


def content(topic, finding, search_to="2026-06-30"):
    return {"topic_key": topic, "topic_text": topic, "data_class": "fictional", "researched_on": "2026-07-01",
            "search_from": "2025-07-01", "search_to": search_to,
            "sources": [{"title": "Fictional %s almanac" % topic, "source_date": "2026-06-01", "accessed": "2026-07-01",
                         "passage": finding, "passage_sha256": hashlib.sha256(finding.encode()).hexdigest()}],
            "findings": [finding], "contradictions": "", "limits": "Fictional fixture.", "confidence": "low"}


class SpyProvider(FakeProvider):
    def __init__(self):
        super().__init__(); self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt); return super().__call__(prompt)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.now = NOW
        clock = lambda: self.now
        self.store = r.ResearchStore(self.root, clock=clock)
        self.exchange = Mock(side_effect=AssertionError("NO QWEN CALL EXPECTED"))
        self.open_lane = OpenLocalLane(self.root, exchange=self.exchange, clock=clock)
        self.provider = SpyProvider()
        self.lane = ExternalLane(self.root, provider=self.provider, clock=clock)
        self.lane.grant(5, 10, (NOW + timedelta(days=400)).isoformat())
        self.log = self.root / "decisions.jsonl"
        self.ids = {}
        self.add("alpha", "Alpha finding (fictional).", approve_days="90")
        self.add("beta", "Beta finding (fictional).", approve_days="10", approve_at=NOW - timedelta(days=40))
        self.add("gamma", "Gamma finding " + ZEBRA, approve_days="90", revoke=True)
        self.add("epsilon", "Epsilon draft finding (fictional).")
        self.add("cognitive decline screening", "Screening finding (fictional).", approve_days="90")

    def add(self, topic, finding, approve_days=None, approve_at=None, revoke=False):
        self.now = approve_at or NOW
        rec, _ = self.store.save_draft(content(topic, finding), lane="test")
        if approve_days:
            r.approve_research(self.store, "alice", rec["id"], rec["artifact_sha"], approve_days)
        if revoke:
            r.revoke_research(self.store, "alice", rec["id"])
        self.now = NOW
        self.ids[topic] = rec["id"]

    def router(self, external=True, principal="alice"):
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        ext = self.lane if external else None
        return RouterBridge(coordinator, principal=principal, response_mode="json", log_path=self.log,
                            enabled={GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH} | ({EXTERNAL} if external else set()),
                            open_lane=self.open_lane, external_lane=ext,
                            research_lane=r.ResearchLane(self.store, external_lane=ext))

    def send(self, *messages, external=True, principal="alice"):
        body = json.dumps({"model": MODEL_ALIAS, "messages": list(messages), "stream": False}).encode()
        _, _, wire = self.router(external, principal).handle("POST", "/v1/chat/completions", body)
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def offer(self, request, *history):
        text, state = self.send(*history, U(request))
        self.assertEqual((state["lane"], state["status"]), (RESEARCH, "confirmation_required"), text)
        return text, [x for x in text.split("\n") if x.startswith("yes ")][0][4:]

    def db(self):
        return self.store.path.read_bytes()

    def calls(self):
        return self.provider.calls, self.exchange.call_count


class ReusableTests(Base):
    def test_reusable_returns_findings_with_no_ai_call_and_no_write(self):
        before = self.db()
        for request in ("research alpha", "Research Alpha "):
            text, state = self.send(U(request))
            self.assertEqual((state["lane"], state["status"], state["record_id"]), (RESEARCH, "reused", self.ids["alpha"]))
            self.assertIn("Alpha finding (fictional).", text)
            self.assertIn("Fictional alpha almanac", text)
            self.assertIn("Limits: Fictional fixture.", text)
            self.assertTrue(text.endswith("Reused record %s, researched 2026-07-01, review by 2027-02-28. No AI call." % self.ids["alpha"]))
        self.assertEqual((self.calls(), self.db()), ((0, 0), before))
        self.assertEqual([(d["lane"], d["rule"]) for d in map(json.loads, self.log.read_text().splitlines())],
                         [(RESEARCH, "fixed-research-phrase")] * 2)

    def test_reuse_works_with_external_lane_off_and_with_the_marker(self):
        self.assertEqual(self.send(U("research alpha"), external=False)[1]["status"], "reused")
        text, state = self.send(S("Pinned: CONFIDENTIAL board notes"), U("research alpha"))
        self.assertEqual(state["status"], "reused"); self.assertIn("Alpha finding", text)
        self.assertEqual(self.calls(), (0, 0))

    def test_wrong_topic_is_not_matched(self):
        for request in ("research cognitive decline tests", "research alphas", "research alpha beta"):
            text, state = self.send(U(request))
            self.assertEqual(state["outcome"], "none", request)
            self.assertNotIn("finding (fictional)", text)
        self.assertEqual(self.send(U("research cognitive decline screening"))[1]["status"], "reused")


class StaleTests(Base):
    def test_stale_is_not_shown_and_offers_an_update_with_topic_and_cutoff_only(self):
        text, code = self.offer("research beta")
        self.assertTrue(text.startswith("Record %s passed its review date on 2026-10-31. Not reused." % self.ids["beta"]))
        self.assertNotIn("Beta finding", text)
        self.assertIn('"What changed on beta since 2026-06-30?"', text)
        self.assertIn("To research only what changed on beta since 2026-06-30", text)
        self.assertEqual(self.calls(), (0, 0))
        before_rows = len(self.store.records())
        text, state = self.send(U("research beta"), A(text), U("yes " + code))
        self.assertEqual((state["status"], state["previous_id"]), ("draft_saved", self.ids["beta"]))
        self.assertEqual(self.provider.prompts, ["What changed on beta since 2026-06-30?"])
        draft = self.store.get(state["record_id"])
        self.assertEqual((draft["status"], draft["previous_id"], len(self.store.records())), ("draft", self.ids["beta"], before_rows + 1))
        # Before approval: still the stale offer, no new call.
        again, _ = self.offer("research beta")
        self.assertNotIn("FAKE EXTERNAL ANSWER", again)
        self.assertEqual(self.provider.calls, 1)
        # Approved update marks the old record superseded and is then reused.
        r.approve_research(self.store, "alice", draft["id"], draft["artifact_sha"])
        self.assertEqual(self.store.get(self.ids["beta"])["status"], "superseded")
        text, state = self.send(U("research beta"))
        self.assertEqual((state["status"], state["record_id"]), ("reused", draft["id"]))
        self.assertEqual(self.provider.calls, 1)

    def test_production_stale_says_not_enabled_and_sends_nothing(self):
        text, state = self.send(U("research beta"), external=False)
        self.assertEqual(text, "Record %s passed its review date on 2026-10-31. Not reused.\n\n"
                               "Research lane not enabled. Nothing sent." % self.ids["beta"])
        self.assertEqual((state["status"], self.calls(), self.lane._pending()), ("not_enabled", (0, 0), {}))

    def test_base_revoked_after_the_offer_is_never_updated(self):
        text, code = self.offer("research beta")
        r.revoke_research(self.store, "alice", self.ids["beta"])
        _, state = self.send(U("research beta"), A(text), U("yes " + code))
        self.assertEqual(state["reason"], "RESEARCH_BASE_NOT_USABLE")
        self.assertEqual(self.provider.calls, 0)


class NoneRevokedDraftTests(Base):
    def test_none_offer_then_yes_makes_exactly_one_call_and_a_draft_that_is_not_reused(self):
        text, code = self.offer("research delta")
        self.assertTrue(text.startswith("No reusable research on delta."))
        self.assertIn('"Research this topic: delta"', text)
        self.assertEqual(self.calls(), (0, 0))
        conversation = (U("research delta"), A(text), U("yes " + code))
        text, state = self.send(*conversation)
        self.assertEqual((state["status"], state["previous_id"]), ("draft_saved", None))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        self.assertIn("approve-research " + state["record_id"], text)
        self.assertEqual(self.provider.prompts, ["Research this topic: delta"])
        _, again = self.send(*conversation)                              # resend / regenerate
        self.assertEqual(again["reason"], "EXTERNAL_CODE_USED")
        self.offer("research delta")                                      # draft is never reused
        self.assertEqual(self.provider.calls, 1)
        draft = self.store.get(state["record_id"])
        r.approve_research(self.store, "alice", draft["id"], draft["artifact_sha"])
        rows = len(self.store.records())
        for _ in range(2):                                                # second time = new router, as after restart
            _, reused = self.send(U("research delta"))
            self.assertEqual((reused["status"], reused["record_id"]), ("reused", draft["id"]))
        self.assertEqual((self.provider.calls, len(self.store.records())), (1, rows))

    def test_revoked_text_is_never_shown_or_logged(self):
        text, _ = self.offer("research gamma")
        self.assertTrue(text.startswith("No reusable research on gamma."))
        _, state = self.send(U("research gamma"), external=False)
        self.assertEqual(state["status"], "not_enabled")
        for blob in (text, self.log.read_text(), (self.root / "external-calls.jsonl").read_text(),
                     (self.root / "external-pending.json").read_text(), repr(self.store.events())):
            self.assertNotIn(ZEBRA, blob); self.assertNotIn("gamma finding", blob.lower())
        self.assertEqual(self.calls(), (0, 0))

    def test_draft_only_topic_is_treated_as_none(self):
        text, _ = self.offer("research epsilon")
        self.assertTrue(text.startswith("No reusable research on epsilon."))
        self.assertNotIn("Epsilon draft finding", text)
        text, state = self.send(U("research epsilon"), external=False)
        self.assertEqual(text, "No reusable research on epsilon.\n\nResearch lane not enabled. Nothing sent.")

    def test_production_none_says_not_enabled(self):
        text, state = self.send(U("research delta"), external=False)
        self.assertEqual(text, "No reusable research on delta.\n\nResearch lane not enabled. Nothing sent.")
        self.assertEqual((state["status"], self.calls()), ("not_enabled", (0, 0)))


class MarkerAllowanceTests(Base):
    def test_confidential_marker_blocks_the_offer_anywhere(self):
        for history in ((), (S("Context: CONFIDENTIAL file"),), (U("this is confidential"), A("ok"))):
            with patch.object(self.lane, "_allowance_left", side_effect=AssertionError("ADMISSION BEFORE MARKER")):
                request = "research confidential patient delta" if not history else "research delta"
                text, state = self.send(*history, U(request))
            self.assertEqual((state["status"], state["reason"]), ("blocked", "EXTERNAL_CONFIDENTIAL"))
            self.assertIn("No offer made; nothing sent.", text)
            self.assertFalse([x for x in text.split("\n") if x.startswith("yes ")])
        self.assertEqual((self.calls(), self.lane._pending()), ((0, 0), {}))

    def test_marker_added_before_yes_blocks_the_send(self):
        text, code = self.offer("research delta")
        _, state = self.send(U("research delta"), A(text), U("confidential note"), A("ok"), U("yes " + code))
        self.assertEqual(state["reason"], "EXTERNAL_CONFIDENTIAL"); self.assertEqual(self.provider.calls, 0)

    def test_no_allowance_means_no_offer(self):
        self.lane.allowance_path.unlink()
        text, state = self.send(U("research delta"))
        self.assertEqual(state["reason"], "EXTERNAL_ALLOWANCE_REQUIRED")
        self.assertIn("No offer made; nothing sent.", text)

    def test_changed_topic_before_yes_is_refused(self):
        text, code = self.offer("research delta")
        _, state = self.send(U("research omega"), A(text), U("yes " + code))
        self.assertEqual(state["reason"], "EXTERNAL_CODE_REQUEST_MISMATCH"); self.assertEqual(self.provider.calls, 0)

    def test_yes_line_stands_alone_and_offer_has_no_marker_word(self):
        text, code = self.offer("research delta")
        lines = text.split("\n")
        i = lines.index("yes " + code)
        self.assertEqual((lines[i - 1], lines[i + 1]), ("", ""))
        self.assertEqual([x for x in lines if code in x], ["yes " + code])
        self.assertNotIn("confidential", text.lower())


class PermissionTests(Base):
    def test_non_owner_gets_the_permission_refusal_and_nothing_is_read(self):
        with patch.object(r.ResearchStore, "for_topic", side_effect=AssertionError("READ BEFORE PERMISSION")):
            for request in ("research alpha", "research beta", "research delta"):
                text, state = self.send(U(request), principal="bob")
                self.assertEqual(state["reason"], "DENIED")
                self.assertNotIn("alpha", text.lower()); self.assertNotIn("not enabled", text)
        self.assertEqual(self.calls(), (0, 0))


if __name__ == "__main__":
    unittest.main()
