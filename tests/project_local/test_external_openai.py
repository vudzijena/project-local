"""Real OpenAI provider behind the SAME gates as the fake one (4 Dec 2026, David). The HTTPS connection is MOCKED:
no network, no key, no cost. Public class only, tripwire, approved prompt, allowance, 6000-byte cap, one call,
no retry, owner code for every send. Label names the model; the log keeps hashes, lengths and token counts only."""
import json
from datetime import timedelta

from src.project_local.anythingllm_bridge import MODEL_ALIAS, PUBLIC_ALIAS
from src.project_local.openai_provider import OpenAIProvider
from tests.project_local.test_confidentiality import Base, ALL_EXTERNAL, CURRENT
from tests.project_local.test_openai_provider import FakeConnection, chat_reply, KEY
from tests.project_local.test_routing_policy import U, S, A, NOW

QUESTION = "Who won the 2031 chess olympiad?"
ANSWER = "I cannot know events in 2031."


class OpenAIGateTests(Base):
    local_reply = "I don't know."

    def setUp(self):
        super().setUp()
        self.http = []                                   # every HTTPS request the provider makes
        self.replies = []
        self.real = OpenAIProvider(KEY, "gpt-4o-mini", connect=lambda: FakeConnection(self.replies, self.http))
        self.lane.provider = self.real

    def offer(self, question=QUESTION, model=PUBLIC_ALIAS, policy=CURRENT, *before):
        text, state = self.ask(model, policy, *before, U(question))
        return text, state

    def code_of(self, offer):
        return offer.split("\n\nyes ")[1].split("\n")[0]

    def log_text(self):
        return self.lane.log_path.read_text(encoding="utf8") if self.lane.log_path.exists() else ""

    def test_offer_then_yes_code_makes_exactly_one_real_call(self):
        offer, state = self.offer()
        self.assertEqual((state["status"], state["escalation"]), ("confirmation_required", "offered"))
        self.assertIn("EXTERNAL provider instead (OpenAI gpt-4o-mini, a real paid service)", offer)
        self.assertEqual(self.http, [])                                     # the offer sends nothing
        self.replies.append((200, chat_reply(ANSWER, {"prompt_tokens": 15, "completion_tokens": 9, "total_tokens": 24})))
        text, state = self.ask(PUBLIC_ALIAS, CURRENT, U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        self.assertEqual(text, "UNCHECKED EXTERNAL ANSWER (OpenAI gpt-4o-mini):\n\n" + ANSWER)
        self.assertEqual((state["status"], state["lane"]), ("unchecked", "EXTERNAL"))
        self.assertIn("(real provider)", state["authority"])
        self.assertEqual(len(self.http), 1)
        self.assertEqual(self.http[0]["body"]["messages"], [{"role": "user", "content": QUESTION}])  # ONLY the question
        self.assertEqual((self.lane.dispatched("openai"), self.lane.dispatched("fake"), self.provider.prompts), (1, 0, []))

    def test_log_has_tokens_hashes_and_lengths_but_no_text_or_key(self):
        offer, _ = self.offer()
        self.replies.append((200, chat_reply(ANSWER, {"prompt_tokens": 15, "completion_tokens": 9, "total_tokens": 24})))
        self.ask(PUBLIC_ALIAS, CURRENT, U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        calls = self.lane.calls()
        sent = [c for c in calls if c["dispatched"]]
        answered = [c for c in calls if c["outcome"] == "ANSWERED"]
        self.assertEqual([(c["step"], c["provider"]) for c in sent], [("confirm", "openai")])
        self.assertEqual(len(answered), 1)
        self.assertEqual(answered[0]["tokens"], {"prompt_tokens": 15, "completion_tokens": 9, "total_tokens": 24})
        self.assertEqual((answered[0]["model"], answered[0]["bytes"], answered[0]["dispatched"]),
                         ("gpt-4o-mini", len(ANSWER.encode()), False))
        logs = self.log_text() + self.log.read_text(encoding="utf8")
        for secret in (QUESTION, ANSWER, KEY, "olympiad", "2031 chess"):
            self.assertNotIn(secret, logs)

    def test_same_code_twice_is_refused_no_second_call(self):
        offer, _ = self.offer()
        self.replies += [(200, chat_reply(ANSWER)), (200, chat_reply(ANSWER))]
        convo = (U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        self.ask(PUBLIC_ALIAS, CURRENT, *convo)
        text, state = self.ask(PUBLIC_ALIAS, CURRENT, *convo)
        self.assertEqual(state["reason"], "EXTERNAL_CODE_USED")
        self.assertEqual((len(self.http), self.lane.dispatched("openai")), (1, 1))

    def test_external_policy_still_needs_the_code_with_openai(self):
        text, state = self.offer(policy=ALL_EXTERNAL)
        self.assertEqual(state["status"], "confirmation_required")
        self.assertEqual(self.decisions()[0]["why"], "real-provider-needs-code")
        _, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))
        self.assertEqual(state["status"], "calculated")
        self.assertEqual(self.http, [])

    def test_confidential_cases_make_zero_calls_and_get_no_offer(self):
        cases = (
            (MODEL_ALIAS, (U(QUESTION),)),                                            # skarva-v1
            (PUBLIC_ALIAS, (U("What did Agnes Thornbury order for lunch? I don't know."),)),   # roster name
            (PUBLIC_ALIAS, (U("Please do not share: " + QUESTION),)),                 # tripwire words
            (PUBLIC_ALIAS, (U("Call 416-555-0199. " + QUESTION),)),                   # phone pattern
            (PUBLIC_ALIAS, (S("Pinned document: fictional lunch menu"), U(QUESTION))),   # attached context
            (PUBLIC_ALIAS, (U("This is confidential. " + QUESTION),)),                # marker word
        )
        for model, messages in cases:
            for policy in (CURRENT, ALL_EXTERNAL):
                with self.subTest(model=model, first=messages[0]["content"][:30], policy=policy["general_question"]):
                    text, state = self.ask(model, policy, *messages)
                    self.assertNotEqual(state["status"], "confirmation_required")
                    self.assertNotIn("\nyes ", text)
        self.assertEqual((self.http, self.lane.dispatched(), self.lane._pending()), ([], 0, {}))

    def test_yes_code_refused_if_conversation_became_confidential(self):
        offer, _ = self.offer()
        self.replies.append((200, chat_reply(ANSWER)))
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, S("Pinned: fictional menu"), U(QUESTION), A(offer),
                            U("yes " + self.code_of(offer)))
        self.assertEqual(state["status"], "blocked")
        _, state = self.ask(MODEL_ALIAS, CURRENT, U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        self.assertEqual(state["status"], "blocked")
        self.assertEqual(self.http, [])

    def test_provider_error_is_one_attempt_no_retry_unit_and_code_used(self):
        offer, _ = self.offer()
        self.replies += [(500, {"error": {"message": "server error"}}), (200, chat_reply(ANSWER))]
        convo = (U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        text, state = self.ask(PUBLIC_ALIAS, CURRENT, *convo)
        self.assertEqual((state["status"], state["reason"]), ("blocked", "EXTERNAL_PROVIDER_FAILURE"))
        self.assertIn("no automatic retry", text)
        self.assertEqual((len(self.http), self.lane.dispatched("openai")), (1, 1))
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, *convo)
        self.assertEqual((state["reason"], len(self.http)), ("EXTERNAL_CODE_USED", 1))

    def test_cap_and_allowance_still_gate_before_any_offer(self):
        from src.project_local.app import Blocked
        big = "Why " + "x" * 6000 + "?"                                    # local lane refuses it first anyway
        _, state = self.offer(big)
        self.assertEqual(state["status"], "blocked")
        with self.assertRaises(Blocked) as caught:                          # the lane's own 6000-byte cap
            self.lane.offer([U(big)], big)
        self.assertEqual(caught.exception.code, "EXTERNAL_ATTEMPT_CAP")
        self.lane.grant(0, 0, (NOW + timedelta(hours=1)).isoformat())
        _, state = self.offer()
        self.assertEqual((state["escalation"], state["reason"]), ("not_offered", "EXTERNAL_ALLOWANCE_ZERO"))
        self.assertEqual((self.http, self.lane._pending()), ([], {}))

    def test_allowance_hourly_limit_counts_real_calls(self):
        self.lane.grant(1, 5, (NOW + timedelta(hours=1)).isoformat())
        offer, _ = self.offer()
        self.replies.append((200, chat_reply(ANSWER)))
        self.ask(PUBLIC_ALIAS, CURRENT, U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        _, state = self.offer("Who won the 2032 chess olympiad?")
        self.assertEqual(state["reason"], "EXTERNAL_ALLOWANCE_HOURLY_LIMIT")
        self.assertEqual(len(self.http), 1)

    def test_research_is_not_offered_with_the_real_provider(self):
        """Owner decision 4 Dec: research stays fake-only (gpt-4o-mini has no web search, so no sourced records)."""
        for policy in (CURRENT, ALL_EXTERNAL):
            text, state = self.ask(PUBLIC_ALIAS, policy, U("research kappa"))
            self.assertEqual((state["status"], state["reason"]), ("not_enabled", "RESEARCH_EXTERNAL_FAKE_ONLY"))
            self.assertIn("FAKE provider for now", text)
            self.assertNotIn("\nyes ", text)
        self.assertEqual((self.http, self.lane._pending(), self.store.records()), ([], {}, []))

    def test_an_older_fake_research_code_never_reaches_openai(self):
        self.lane.provider = self.provider                                  # fake: offer made with a code
        offer, state = self.ask(PUBLIC_ALIAS, CURRENT, U("research kappa"))
        self.assertEqual(state["status"], "confirmation_required")
        self.lane.provider = self.real                                      # runner restarted in openai mode
        self.replies.append((200, chat_reply("Kappa is a Greek letter.")))
        text, state = self.ask(PUBLIC_ALIAS, CURRENT, U("research kappa"), A(offer), U("yes " + self.code_of(offer)))
        self.assertEqual((state["status"], state["reason"]), ("blocked", "RESEARCH_EXTERNAL_FAKE_ONLY"))
        self.assertEqual((self.http, self.lane.dispatched(), self.store.records()), ([], 0, []))

    def test_lane_research_calls_refuse_a_real_provider(self):
        from src.project_local.app import Blocked
        for call in (lambda: self.lane.research_offer("Research this topic: kappa"),
                     lambda: self.lane.research_send("ABCDEF", "Research this topic: kappa")):
            with self.assertRaises(Blocked) as caught:
                call()
            self.assertEqual(caught.exception.code, "RESEARCH_EXTERNAL_FAKE_ONLY")
        self.assertEqual((self.http, self.lane.dispatched()), ([], 0))

    def test_output_cap_is_500_tokens(self):
        """Owner decision 4 Dec (cost bound, R11)."""
        offer, _ = self.offer()
        self.replies.append((200, chat_reply(ANSWER)))
        self.ask(PUBLIC_ALIAS, CURRENT, U(QUESTION), A(offer), U("yes " + self.code_of(offer)))
        self.assertEqual(self.http[0]["body"]["max_completion_tokens"], 500)


class FakeProviderUnchanged(Base):
    """The fake provider keeps its label, no-code external and counts as fake, not real."""
    def test_fake_label_and_counters(self):
        text, state = self.ask(PUBLIC_ALIAS, ALL_EXTERNAL, U("2+3"))
        self.assertTrue(text.startswith("UNCHECKED EXTERNAL ANSWER (FAKE provider in Development"))
        self.assertIn("(fake provider)", state["authority"])
        self.assertEqual((self.lane.dispatched("fake"), self.lane.dispatched("openai")), (1, 0))
        self.assertFalse(any(c["outcome"] == "ANSWERED" for c in self.lane.calls()))

    def test_entries_before_4_dec_without_provider_count_as_fake(self):
        self.lane.state.mkdir(parents=True, exist_ok=True)
        with open(self.lane.log_path, "a", encoding="utf8") as log:
            log.write(json.dumps({"time": NOW.timestamp(), "step": "confirm", "outcome": "DISPATCH", "dispatched": True,
                                  "sha256": "0" * 64, "bytes": 3}) + "\n")
        self.assertEqual((self.lane.dispatched("fake"), self.lane.dispatched("openai"), self.lane.dispatched()), (1, 0, 1))


class AnythingLLMHistoryTests(Base):
    """6 Dec (owner): AnythingLLM sends the WHOLE chat on every turn. The "yes <code>" request therefore also holds the
    approved workspace prompt, the question, and Skarva's own reply (Qwen's answer + the offer). The tripwire must not
    fire on Skarva's own offer text, and the code must still match the original question."""

    local_reply = "I don't know."
    code_of = OpenAIGateTests.code_of

    def setUp(self):
        super().setUp()
        self.http, self.replies = [], []
        self.real = OpenAIProvider(KEY, "gpt-4o-mini", connect=lambda: FakeConnection(self.replies, self.http))
        self.lane.provider = self.real
        from src.project_local.confidentiality import Classifier, approve_public_prompt
        from tests.project_local.test_confidentiality import PROMPT
        self.prompt = PROMPT
        state = self.root / "prompt-state"; state.mkdir()
        path = self.root / "prompt.txt"; path.write_bytes(PROMPT.encode("utf8"))
        self.assertEqual(approve_public_prompt(state, path)["status"], "approved")
        self.classifier = Classifier(state=state)

    def router(self, policy_=None, external=True):
        bridge = super().router(policy_, external)
        bridge.classes = self.classifier                                    # runner: Classifier(state=STATE)
        return bridge

    def anythingllm_round_trip(self, question):
        offer, state = self.ask(PUBLIC_ALIAS, CURRENT, S(self.prompt), U(question))
        self.assertEqual((state["status"], state["escalation"]), ("confirmation_required", "offered"))
        self.assertEqual((self.decisions()[0]["class"], self.decisions()[0]["rules"]), ("public", []))
        self.replies.append((200, chat_reply(ANSWER)))
        history = (S(self.prompt), U(question), A(offer), U("yes " + self.code_of(offer)))   # exactly what AnythingLLM sends
        text, state = self.ask(PUBLIC_ALIAS, CURRENT, *history)
        last = self.decisions()[-1]
        return text, state, last

    def test_yes_with_the_full_anythingllm_history_makes_exactly_one_call(self):
        text, state, last = self.anythingllm_round_trip(QUESTION)
        self.assertEqual((last["class"], last["rules"], last["setting"]), ("public", [], "ask_first"))
        self.assertEqual(text, "UNCHECKED EXTERNAL ANSWER (OpenAI gpt-4o-mini):\n\n" + ANSWER)
        self.assertEqual(len(self.http), 1)
        self.assertEqual(self.http[0]["body"]["messages"], [{"role": "user", "content": QUESTION}])  # not the history

    def test_offer_hash_that_looked_like_a_phone_number_no_longer_blocks(self):
        """Before 7 Dec the offer showed 'sha256 <12 hex>'; about 2% of prefixes look like a phone or health-card number
        (this question's was 2302120079c6), so the yes reply became Confidential. The offer no longer shows it."""
        question = "Who won the 2031 chess olympiad, game 15?"
        text, state, last = self.anythingllm_round_trip(question)
        self.assertEqual((last["class"], last["rules"]), ("public", []))
        self.assertEqual(len(self.http), 1)
        self.assertEqual(self.http[0]["body"]["messages"], [{"role": "user", "content": question}])

    def test_skarva_offer_text_never_trips_the_tripwire(self):
        from src.project_local.confidentiality import tripwire, load_roster
        roster = load_roster()
        self.lane.grant(60, 200, (NOW + timedelta(hours=1)).isoformat())
        local = "UNCHECKED LOCAL ANSWER (local Qwen 2.5 3B; not verified, may be wrong):\n\nI don't know.\n\n"
        for i in range(300):
            question = "Who won the 2031 chess olympiad, game %d?" % i
            offer, _ = self.lane.offer([U(question)], question)
            self.assertEqual(tripwire([local + offer], roster), [], offer)
        self.assertNotIn("sha256", offer)
        self.assertIn("privacy", offer)                                     # 'privacy' is not the word 'private'

    def test_a_tripwire_hit_in_the_local_answer_still_blocks_the_yes(self):
        """Fail closed: the whole history is still checked, so a risky word in Qwen's answer keeps the yes local."""
        offer, _ = self.ask(PUBLIC_ALIAS, CURRENT, S(self.prompt), U(QUESTION))
        risky = offer.replace("I don't know.", "I don't know; that is private.")
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, S(self.prompt), U(QUESTION), A(risky), U("yes " + self.code_of(offer)))
        self.assertEqual(state["status"], "blocked")
        self.assertEqual(self.decisions()[-1]["rules"], ["word-private"])
        self.assertEqual(self.http, [])

    def test_code_still_bound_to_the_original_question(self):
        offer, _ = self.ask(PUBLIC_ALIAS, CURRENT, S(self.prompt), U(QUESTION))
        _, state = self.ask(PUBLIC_ALIAS, CURRENT, S(self.prompt), U("Who won the 2032 chess olympiad?"), A(offer),
                            U("yes " + self.code_of(offer)))
        self.assertEqual(state["reason"], "EXTERNAL_CODE_REQUEST_MISMATCH")
        self.assertEqual(self.http, [])
