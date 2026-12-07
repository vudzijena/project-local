"""Confidentiality check (2 Dec 2026, owner; confidential-check-options recommendation D + B + A), built one change
at a time. Change 1 (D): two model names = two data classes. skarva-public is the ONLY Public class; skarva-v1 is
Confidential and forces local_only for every task, whatever routing-policy.json says. Fakes only: no model, socket or
real provider."""
import json
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from src.project_local.confidentiality import (Classifier, DEFAULT_ROSTER, load_roster, approve_public_prompt,
                                               revoke_public_prompt, load_approved_prompt, prompt_hash)
from src.project_local.anythingllm_bridge import MODEL_ALIAS, PUBLIC_ALIAS, MODEL_NAMES, model_class, models_list
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL, EXTERNAL, RESEARCH
from src.project_local import research as r
from src.project_local import routing_policy as rp
from tests.project_local.test_routing_policy import Base as PolicyBase, U, S, A, ARTIFACT

ALL_EXTERNAL = {t: "external" for t in rp.TASKS}
CURRENT = {"summary": "local_only", "math": "local_only", "general_question": "ask_first", "research": "ask_first"}


class Base(PolicyBase):
    def router(self, policy_=None, external=True):
        ext = self.lane if external else None
        return RouterBridge(self.coordinator, principal="alice", response_mode="json", log_path=self.log,
                            enabled={GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH} | ({EXTERNAL} if external else set()),
                            open_lane=self.open_lane, external_lane=ext,
                            research_lane=r.ResearchLane(self.store, external_lane=ext),
                            policy=rp.ALL_LOCAL if policy_ is None else policy_, classes=True)

    def ask(self, model, policy_, *messages):
        body = json.dumps({"model": model, "messages": list(messages), "stream": False}).encode()
        _, _, wire = self.router(policy_).handle("POST", "/v1/chat/completions", body)
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]


class ModelClassTests(Base):
    def test_models_list_has_exactly_the_two_names_and_their_classes(self):
        self.assertEqual(MODEL_NAMES, ("skarva-v1", "skarva-public"))
        listed = models_list()
        self.assertEqual(listed["object"], "list")
        self.assertEqual([(m["id"], m["skarva_class"]) for m in listed["data"]],
                         [("skarva-v1", "confidential"), ("skarva-public", "public")])

    def test_only_skarva_public_is_public(self):
        self.assertEqual(model_class(PUBLIC_ALIAS), "public")
        for name in (MODEL_ALIAS, "gpt-4o", "SKARVA-PUBLIC", "skarva-public ", "", None, 1):
            self.assertEqual(model_class(name), "confidential")

    def test_skarva_v1_forces_local_only_even_when_every_setting_is_external(self):
        for text, status in (("2+3", "calculated"), ("Capital of France?", "unchecked"),
                             ("summarise meeting planning", "draft")):
            with self.subTest(text=text):
                _, state = self.ask(MODEL_ALIAS, ALL_EXTERNAL, U(text))
                self.assertEqual(state["status"], status)
        self.assertEqual(self.outside_calls(), 0)
        self.assertTrue(all((d["class"], d["setting"], d["why"], d["rules"]) ==
                            ("confidential", "local_only", "confidential-class", ["model-confidential"])
                            for d in self.decisions()))

    def test_skarva_v1_gets_no_offer_under_ask_first(self):
        self.local_reply = "I don't know."
        text, state = self.ask(MODEL_ALIAS, CURRENT, U("Who won the 2031 chess olympiad?"))
        self.assertEqual(state["status"], "unchecked")
        self.assertNotIn("yes ", text)
        self.assertEqual((self.lane._pending(), self.outside_calls()), ({}, 0))

    def test_skarva_public_follows_the_policy_file(self):
        text, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))
        self.assertEqual((state["lane"], state["policy"]["class"], state["policy"]["setting"]), (EXTERNAL, "public", "external"))
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, U("2+3"))
        self.assertEqual(state["status"], "calculated")
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, U("summarise meeting planning"))   # bridge accepts the name
        self.assertEqual(state["status"], "draft")
        self.assertEqual(self.outside_calls(), 1)

    def test_unknown_names_are_still_refused(self):
        _, state = self.ask("gpt-4o", ALL_EXTERNAL, U("2+3"))
        self.assertEqual(state["reason"], "MODEL_NAME_RETIRED")
        self.assertEqual(self.outside_calls(), 0)


class TripwireTests(unittest.TestCase):
    """Change 2 (B): block-only tripwire over the whole conversation."""

    def setUp(self):
        self.classifier = Classifier()

    def check(self, *messages, model=PUBLIC_ALIAS):
        return self.classifier.classify(model, list(messages))

    def test_roster_file_is_fictional_and_loads(self):
        value = json.loads(DEFAULT_ROSTER.read_text(encoding="utf8"))
        self.assertEqual(value["data_class"], "fictional")
        self.assertIn("agnes thornbury", load_roster())

    def test_plain_public_questions_pass(self):
        for text in ("What is the capital city of Australia?", "Who is the president of France?", "2+3",
                     "summarise meeting planning", "research alpha", "Explain photosynthesis in two sentences.",
                     "How many residential streets are in a grid of 4 by 5?", "The year 2031 had 365 days."):
            with self.subTest(text=text):
                self.assertEqual(self.check(U(text)), ("public", []))

    def test_each_word_blocks(self):
        cases = {"Is this CONFIDENTIAL?": "word-confidential", "a private matter": "word-private",
                 "Privately, what is 2+3?": "word-private", "the patient in room 4": "word-patient",
                 "all Patients": "word-patient", "a resident asked": "word-resident", "Residents' lunch": "word-resident",
                 "Please do not share this": "word-do-not-share", "do\nnot   share": "word-do-not-share"}
        for text, rule in cases.items():
            with self.subTest(text=text):
                data_class, rules = self.check(U(text))
                self.assertEqual(data_class, "confidential")
                self.assertIn(rule, rules)

    def test_roster_names_block_in_any_case_spacing_or_width(self):
        for text in ("Agnes Thornbury asked about lunch", "what did agnes  thornbury say", "LUCIA FENWICK-RAO",
                     "\uff21gnes Thornbury"):                                  # full-width A
            with self.subTest(text=text):
                self.assertEqual(self.check(U(text)), ("confidential", ["roster-name"]))
        self.assertEqual(self.check(U("Agnes is a common name")), ("public", []))   # first name alone is not a hit

    def test_patterns_block(self):
        cases = {"call 416-555-0199": "pattern-phone", "(905) 555 0142": "pattern-phone",
                 "write to nora.k@example.org": "pattern-email", "DOB 1984-03-12": "pattern-dob",
                 "date of birth?": "pattern-dob", "born on 12/03/1984": "pattern-dob",
                 "card 1234-567-890-AB": "pattern-health-card", "card 1234 567 890": "pattern-health-card"}
        for text, rule in cases.items():
            with self.subTest(text=text):
                data_class, rules = self.check(U(text))
                self.assertEqual(data_class, "confidential")
                self.assertIn(rule, rules)

    def test_whole_conversation_is_checked_every_role(self):
        for messages in ([U("Agnes Thornbury"), A("ok"), U("2+3")], [A("the patient file"), U("2+3")],
                         [S("resident list"), U("2+3")]):
            with self.subTest(messages=messages):
                self.assertEqual(self.check(*messages)[0], "confidential")
        self.assertEqual(Classifier().classify(PUBLIC_ALIAS, [U("2+3")], context="do not share")[0], "confidential")

    def test_skarva_v1_reports_tripwire_rules_too(self):
        self.assertEqual(self.check(U("a private note"), model=MODEL_ALIAS),
                         ("confidential", ["model-confidential", "word-private"]))

    def test_missing_or_broken_roster_blocks(self):
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "roster.json"
            for content in (None, "not json", "[]", '{"names": []}', '{"names": [1]}', '{"names": ["x"]}'):
                with self.subTest(content=content):
                    if content is not None:
                        bad.write_text(content, encoding="utf8")
                    self.assertEqual(Classifier(bad).classify(PUBLIC_ALIAS, [U("2+3")]), ("confidential", ["roster-unavailable"]))


class TripwireRouterTests(Base):
    def test_public_name_with_tripwire_hit_stays_local_and_log_has_no_text(self):
        _, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("What did Agnes Thornbury order? 416-555-0199"))
        self.assertEqual((state["lane"], self.outside_calls()), (OPEN_LOCAL, 0))
        entry = self.decisions()[-1]
        self.assertEqual((entry["class"], entry["rules"], entry["setting"], entry["why"]),
                         ("confidential", ["pattern-phone", "roster-name"], "local_only", "confidential-class"))
        raw = self.log.read_text(encoding="utf8").lower()
        for leak in ("agnes", "thornbury", "416-555-0199"):
            self.assertNotIn(leak, raw)


class AttachedContextTests(Base):
    """Change 3 (A): pinned documents or attachments (system-message context) block outside routes."""

    def test_any_system_message_blocks_even_harmless_text(self):
        c = Classifier()
        self.assertEqual(c.classify(PUBLIC_ALIAS, [S("Pinned: fictional lunch menu"), U("2+3")]),
                         ("confidential", ["attached-context"]))
        self.assertEqual(c.classify(PUBLIC_ALIAS, [U("2+3")], context="pinned text"), ("confidential", ["attached-context"]))
        self.assertEqual(c.classify(PUBLIC_ALIAS, [S("   "), U("2+3")]), ("public", []))      # empty system message

    def test_non_text_content_blocks(self):
        self.assertEqual(Classifier().classify(PUBLIC_ALIAS, [{"role": "user", "content": [{"type": "image_url"}]}])[0],
                         "confidential")

    def test_pinned_document_with_external_policy_stays_local(self):
        _, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, S("Pinned: fictional lunch menu"), U("Capital of France?"))
        self.assertEqual((state["lane"], self.outside_calls(), self.decisions()[-1]["rules"]), (OPEN_LOCAL, 0, ["attached-context"]))


class RealProvider:
    """Stand-in for a future real provider: simulated is False. Counts calls; opens nothing."""
    simulated = False

    def __init__(self):
        self.calls = 0

    def __call__(self, prompt):
        self.calls += 1
        return "REAL-STAND-IN ANSWER"


class CodeRuleTests(Base):
    """Change 4: real outside calls always need the owner code; no-code external only with FAKE and only Public."""

    def use_real_provider(self):
        self.real = RealProvider()
        self.lane.provider = self.real

    def test_external_setting_with_a_real_provider_becomes_ask_first(self):
        self.use_real_provider()
        self.local_reply = "I don't know."
        text, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("Who won the 2031 chess olympiad?"))
        self.assertEqual((state["status"], state["escalation"]), ("confirmation_required", "offered"))
        self.assertEqual(self.decisions()[0]["why"], "real-provider-needs-code")
        self.assertEqual(self.real.calls, 0)
        _, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))           # math: calculator answers, no offer
        self.assertEqual((state["status"], self.real.calls), ("calculated", 0))
        text, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("research delta"))
        self.assertEqual((state["status"], self.real.calls, self.store.records()), ("not_enabled", 0, []))  # 4 Dec: research fake-only

    def test_send_direct_refuses_a_real_provider(self):
        self.use_real_provider()
        from src.project_local.app import Blocked
        with self.assertRaises(Blocked) as caught:
            self.lane.send_direct([U("2+3")], "2+3", task="math")
        self.assertEqual((caught.exception.code, self.real.calls, self.lane.dispatched()), ("EXTERNAL_DIRECT_FAKE_ONLY", 0, 0))

    def test_real_provider_sends_once_after_the_code(self):
        self.use_real_provider()
        self.local_reply = "I don't know."
        q = "Who won the 2031 chess olympiad?"
        offer, _ = self.ask(PUBLIC_ALIAS, CURRENT, U(q))
        code = offer.split("\n\nyes ")[1].split("\n")[0]
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, U(q), A(offer), U("yes " + code))
        self.assertEqual((state["lane"], self.real.calls), (EXTERNAL, 1))

    def test_fake_provider_and_public_still_send_without_a_code(self):
        _, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))
        self.assertEqual((state["lane"], self.outside_calls(), self.provider.prompts), (EXTERNAL, 1, ["2+3"]))


class ErrorBlocksTests(Base):
    """Change 5: any error = block (confidential, local_only). Log holds class and rule codes only."""

    def router_with(self, classifier):
        router = self.router(ALL_EXTERNAL)
        router.classes = classifier
        return router

    def send_with(self, classifier, text="2+3"):
        body = json.dumps({"model": PUBLIC_ALIAS, "messages": [U(text)], "stream": False}).encode()
        value = json.loads(self.router_with(classifier).handle("POST", "/v1/chat/completions", body)[2])
        return value["skarva"]

    def test_classifier_crash_or_odd_answer_blocks(self):
        crash = type("Crash", (), {"classify": lambda self, *a: 1 / 0})()
        odd = type("Odd", (), {"classify": lambda self, *a: ("PUBLIC", [])})()
        mixed = type("Mixed", (), {"classify": lambda self, *a: ("public", ["word-private"])})()
        for name, classifier, rules in (("crash", crash, ["classifier-error"]), ("odd", odd, ["classifier-error"]),
                                        ("mixed", mixed, ["word-private"])):
            with self.subTest(name):
                state = self.send_with(classifier)
                self.assertEqual(state["status"], "calculated")
                self.assertEqual((self.decisions()[-1]["class"], self.decisions()[-1]["rules"]), ("confidential", rules))
        self.assertEqual(self.outside_calls(), 0)

    def test_classifier_internal_error_blocks(self):
        self.assertEqual(Classifier().classify(PUBLIC_ALIAS, "not a list"), ("confidential", ["classifier-error"]))
        self.assertEqual(Classifier(roster_path=None).classify(PUBLIC_ALIAS, [U("2+3")]),
                         ("confidential", ["roster-unavailable"]))

    def test_log_entry_fields_are_codes_only(self):
        self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))
        entry = self.decisions()[-1]
        self.assertEqual(set(entry), {"time", "lane", "rule", "sha256", "bytes", "task", "setting", "why", "class", "rules"})
        self.assertEqual((entry["class"], entry["rules"]), ("public", []))


PROMPT = "Answer the user's question."


class ApprovedPromptTests(Base):
    """A2 fix (2 Dec): one owner-approved exact workspace prompt is not attached-context, for skarva-public only."""

    def setUp(self):
        super().setUp()
        self.state = self.root / "prompt-state"
        self.state.mkdir()
        self.classifier = Classifier(state=self.state)

    def approve(self, text):
        path = self.root / "prompt.txt"
        path.write_bytes(text.encode("utf8"))
        return approve_public_prompt(self.state, path)

    def check(self, *messages, model=PUBLIC_ALIAS):
        return self.classifier.classify(model, list(messages))

    def test_exact_prompt_is_public_and_only_the_hash_is_stored(self):
        result = self.approve("  Answer the user's question.\r\n")       # outer spaces and CRLF from Notepad
        self.assertEqual((result["status"], result["bytes"]), ("approved", len(PROMPT)))
        stored = (self.state / "public-prompt.json").read_text(encoding="utf8")
        self.assertNotIn("question", stored)
        self.assertEqual(load_approved_prompt(self.state), prompt_hash(PROMPT)[0])
        for variant in (PROMPT, " " + PROMPT + "\n", PROMPT + "\r\n"):
            with self.subTest(variant=variant):
                self.assertEqual(self.check(S(variant), U("Capital of France?")), ("public", []))

    def test_prompt_with_an_extra_line_or_any_change_is_attached_context(self):
        self.approve(PROMPT)
        for text in (PROMPT + "\nToday is 2 December.", PROMPT + "\nBe brief.", "Answer the user's question",
                     "answer the user's question.", "Answer  the user's question."):
            with self.subTest(text=text):
                data_class, rules = self.check(S(text), U("Capital of France?"))
                self.assertEqual(data_class, "confidential")
                self.assertIn("attached-context", rules)

    def test_pinned_document_text_is_still_attached_context(self):
        self.approve(PROMPT)
        doc = "Context:\n[CONTEXT 0]: fictional lunch menu: soup, bread\n[END CONTEXT 0]"
        for messages in ([S(PROMPT + "\n\n" + doc), U("What is on the menu?")],
                         [S(PROMPT), S(doc), U("What is on the menu?")], [S(doc), U("What is on the menu?")]):
            with self.subTest(n=len(messages)):
                self.assertEqual(self.check(*messages), ("confidential", ["attached-context"]))

    def test_other_model_with_the_same_prompt_is_confidential(self):
        self.approve(PROMPT)
        self.assertEqual(self.check(S(PROMPT), U("Capital of France?"), model=MODEL_ALIAS),
                         ("confidential", ["attached-context", "model-confidential"]))

    def test_missing_broken_or_revoked_file_means_no_approved_prompt(self):
        self.assertEqual(self.check(S(PROMPT), U("2+3")), ("confidential", ["attached-context"]))      # missing
        for broken in ("not json", "{}", '{"sha256": "abc"}', "[]"):
            (self.state / "public-prompt.json").write_text(broken, encoding="utf8")
            self.assertEqual(self.check(S(PROMPT), U("2+3")), ("confidential", ["attached-context"]))
        self.approve(PROMPT)
        self.assertEqual(self.check(S(PROMPT), U("2+3"))[0], "public")
        self.assertEqual(revoke_public_prompt(self.state), {"status": "revoked", "changed": True})
        self.assertEqual(self.check(S(PROMPT), U("2+3")), ("confidential", ["attached-context"]))
        self.assertEqual(revoke_public_prompt(self.state)["changed"], False)
        self.assertEqual(Classifier().classify(PUBLIC_ALIAS, [S(PROMPT), U("2+3")])[0], "confidential")  # no state

    def test_tripwire_still_runs_over_the_approved_prompt(self):
        text = "Answer the user's question. Never reveal private notes."
        result = self.approve(text)
        self.assertEqual((result["status"], result["tripwire_warning"]), ("approved", ["word-private"]))
        self.assertEqual(self.check(S(text), U("Capital of France?")), ("confidential", ["word-private"]))

    def test_bad_files_are_refused(self):
        self.assertEqual(approve_public_prompt(self.state, self.root / "nope.txt")["reason"], "PUBLIC_PROMPT_FILE_MISSING")
        for data, reason in ((b"  \r\n ", "PUBLIC_PROMPT_EMPTY"), (b"\xff\xfe", "PUBLIC_PROMPT_NOT_UTF8"),
                             (b"x" * 9000, "PUBLIC_PROMPT_TOO_LONG")):
            (self.root / "bad.txt").write_bytes(data)
            self.assertEqual(approve_public_prompt(self.state, self.root / "bad.txt")["reason"], reason)
        self.assertFalse((self.state / "public-prompt.json").exists())

    def test_router_goes_outside_and_logs_only_the_system_hash(self):
        self.approve(PROMPT)
        router = self.router(ALL_EXTERNAL)
        router.classes = self.classifier
        body = json.dumps({"model": PUBLIC_ALIAS, "messages": [S(PROMPT), U("Capital of France?")], "stream": False}).encode()
        state = json.loads(router.handle("POST", "/v1/chat/completions", body)[2])["skarva"]
        self.assertEqual((state["lane"], self.outside_calls(), self.provider.prompts), (EXTERNAL, 1, ["Capital of France?"]))
        entry = self.decisions()[-1]
        self.assertEqual((entry["class"], entry["rules"]), ("public", []))
        self.assertEqual(entry["system"], [{"sha256": prompt_hash(PROMPT)[0], "bytes": len(PROMPT)}])
        self.assertNotIn("answer the user", self.log.read_text(encoding="utf8").lower())
        self.assertNotIn("system", state)


if __name__ == "__main__":
    unittest.main()
