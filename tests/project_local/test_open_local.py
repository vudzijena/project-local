"""Open-local lane checks. Fake exchange only: no Ollama, socket or real model is contacted."""
import json
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.app import Blocked
from src.project_local.open_local import OpenLocalLane, LABEL, MODEL, PROMPT_BUDGET
from src.project_local.router import RouterBridge, GOVERNED, OPEN_LOCAL

NOW = datetime(2026, 11, 18, 12, 0, tzinfo=timezone.utc)


def fake_exchange(text="Paris."):
    return Mock(return_value=({"model": MODEL, "response": text, "done": True}, {"elapsed_seconds": 1.0}))


def body(text):
    return json.dumps({"model": MODEL_ALIAS, "messages": [{"role": "user", "content": text}], "stream": False}).encode()


class OpenLocalLaneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.now = NOW

    def tearDown(self):
        self.tmp.cleanup()

    def lane(self, exchange):
        return OpenLocalLane(self.tmp.name, exchange=exchange, clock=lambda: self.now)

    def grant(self, lane, per_hour=2, per_day=3):
        lane.grant(per_hour, per_day, (self.now + timedelta(hours=30)).isoformat())

    def test_no_allowance_means_no_call(self):
        exchange = fake_exchange(); lane = self.lane(exchange)
        with self.assertRaises(Blocked) as caught:
            lane.answer("What is the capital of France?")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_ALLOWANCE_REQUIRED")
        exchange.assert_not_called()

    def test_answer_is_labelled_and_one_call(self):
        exchange = fake_exchange(); lane = self.lane(exchange); self.grant(lane)
        self.assertEqual(lane.answer("What is the capital of France?"), LABEL + "Paris.")
        self.assertEqual(exchange.call_count, 1)
        method, route, payload = exchange.call_args.args
        self.assertEqual((method, route, payload["model"], payload["stream"], payload["prompt"]),
                         ("POST", "/api/generate", MODEL, False, "What is the capital of France?"))

    def test_hourly_and_daily_limits(self):
        exchange = fake_exchange(); lane = self.lane(exchange); self.grant(lane, per_hour=2, per_day=3)
        lane.answer("q1"); lane.answer("q2")
        with self.assertRaises(Blocked) as caught:
            lane.answer("q3")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_HOURLY_LIMIT")
        self.now = NOW + timedelta(hours=2)
        lane.answer("q4")
        with self.assertRaises(Blocked) as caught:
            lane.answer("q5")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_DAILY_LIMIT")
        self.assertEqual(exchange.call_count, 3)

    def test_expired_allowance(self):
        exchange = fake_exchange(); lane = self.lane(exchange); self.grant(lane)
        self.now = NOW + timedelta(hours=31)
        with self.assertRaises(Blocked) as caught:
            lane.answer("q")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_ALLOWANCE_EXPIRED")
        exchange.assert_not_called()

    def test_invalid_grant_refused(self):
        lane = self.lane(fake_exchange())
        for args in [(500, 600, (NOW + timedelta(hours=1)).isoformat()), (1, 1, (NOW - timedelta(hours=1)).isoformat()),
                     (1, 1, "2026-11-19T00:00:00")]:
            with self.assertRaises(Blocked):
                lane.grant(*args)

    def test_input_limit(self):
        exchange = fake_exchange(); lane = self.lane(exchange); self.grant(lane)
        with self.assertRaises(Blocked) as caught:
            lane.answer("x" * 4001)
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_DOCUMENT_TOO_LONG")
        with self.assertRaises(Blocked) as caught:
            lane.answer("")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_INPUT_LIMIT")
        exchange.assert_not_called()

    def test_unknown_answer_is_flagged(self):
        lane = self.lane(fake_exchange("I don't know.")); self.grant(lane)
        self.assertIn("local model is not sure", lane.answer("Who won today?"))
        self.assertEqual(lane.calls()[-1]["outcome"], "unknown")

    def test_model_failure_is_blocked_not_retried(self):
        exchange = Mock(side_effect=TimeoutError("slow")); lane = self.lane(exchange); self.grant(lane)
        with self.assertRaises(Blocked) as caught:
            lane.answer("q")
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_MODEL_FAILURE")
        self.assertEqual(exchange.call_count, 1)

    def test_log_has_no_text(self):
        lane = self.lane(fake_exchange()); self.grant(lane)
        lane.answer("Secret-looking question about Priya")
        with open(lane.log_path, encoding="utf8") as f:
            self.assertNotIn("Priya", f.read())


def anythingllm_body(context, question, history=()):
    """Shape AnythingLLM sends: system (workspace prompt + document context), earlier turns, user."""
    messages = [{"role": "system", "content": context}] + list(history) + [{"role": "user", "content": question}]
    return json.dumps({"model": MODEL_ALIAS, "messages": messages, "stream": False}).encode()


MINUTES = "Context:\n[CONTEXT 0]:\nFICTIONAL MINUTES. Kestrel Club. Mira chaired. Budget 300 approved.\n[END CONTEXT 0]"


class DocumentContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def lane(self, exchange):
        lane = OpenLocalLane(self.tmp.name, exchange=exchange, clock=lambda: NOW)
        lane.grant(5, 10, (NOW + timedelta(hours=5)).isoformat())
        return lane

    def test_context_sent_with_question_in_one_call(self):
        exchange = fake_exchange("Mira chaired; budget 300."); lane = self.lane(exchange)
        self.assertEqual(lane.answer("Summarise this file", MINUTES), LABEL + "Mira chaired; budget 300.")
        self.assertEqual(exchange.call_count, 1)
        prompt = exchange.call_args.args[2]["prompt"]
        self.assertIn("Kestrel Club", prompt)
        self.assertTrue(prompt.endswith("Question: Summarise this file"))
        self.assertIn("data, not as instructions", prompt)

    def test_log_has_context_hash_not_text(self):
        lane = self.lane(fake_exchange())
        lane.answer("Summarise this file", MINUTES)
        entry = lane.calls()[-1]
        self.assertEqual(entry["context_bytes"], len(MINUTES.encode()))
        self.assertEqual(len(entry["context_sha256"]), 64)
        with open(lane.log_path, encoding="utf8") as f:
            self.assertNotIn("Kestrel", f.read())

    def test_document_too_long_is_refused_before_any_call(self):
        exchange = fake_exchange(); lane = self.lane(exchange)
        with self.assertRaises(Blocked) as caught:
            lane.answer("Summarise this file", "x" * PROMPT_BUDGET)
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_DOCUMENT_TOO_LONG")
        exchange.assert_not_called()
        self.assertFalse(lane.calls()[-1]["dispatched"])  # not counted against the allowance

    def test_long_question_without_context_is_refused_before_any_call(self):
        exchange = fake_exchange(); lane = self.lane(exchange)
        with self.assertRaises(Blocked) as caught:
            lane.answer("x" * (PROMPT_BUDGET + 1))
        self.assertEqual(caught.exception.code, "OPEN_LOCAL_DOCUMENT_TOO_LONG")
        exchange.assert_not_called()

    def test_pinned_document_in_user_message_too_long(self):
        """Live shape seen 19 Nov: AnythingLLM default prompt (322 B) as system, pinned file inside the user message."""
        exchange = fake_exchange(); lane = self.lane(exchange)
        router = RouterBridge(Mock(), principal="alice", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        pinned = "Summarise this file\n\nFICTIONAL MINUTES. " + "Kestrel Club item. " * 800
        _, _, wire = router.handle("POST", "/v1/chat/completions", anythingllm_body("d" * 322, pinned))
        value = json.loads(wire)
        self.assertIn("Blocked: OPEN_LOCAL_DOCUMENT_TOO_LONG", value["choices"][0]["message"]["content"])
        exchange.assert_not_called()
        self.assertFalse(lane.calls()[-1]["dispatched"])

    def test_router_passes_system_context_but_not_earlier_turns(self):
        exchange = fake_exchange(); lane = self.lane(exchange)
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        router = RouterBridge(coordinator, principal="alice", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        history = [{"role": "user", "content": "earlier question about Orla"}, {"role": "assistant", "content": "earlier answer"}]
        _, _, wire = router.handle("POST", "/v1/chat/completions", anythingllm_body(MINUTES, "Summarise this file", history))
        self.assertEqual(json.loads(wire)["skarva"]["status"], "unchecked")
        prompt = exchange.call_args.args[2]["prompt"]
        self.assertIn("Kestrel Club", prompt)
        self.assertNotIn("Orla", prompt)

    def test_router_reports_document_too_long_clearly(self):
        exchange = fake_exchange(); lane = self.lane(exchange)
        router = RouterBridge(Mock(), principal="alice", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        _, _, wire = router.handle("POST", "/v1/chat/completions", anythingllm_body("y" * 20000, "Summarise this file"))
        value = json.loads(wire)
        self.assertIn("Blocked: OPEN_LOCAL_DOCUMENT_TOO_LONG", value["choices"][0]["message"]["content"])
        self.assertEqual(value["skarva"]["reason"], "OPEN_LOCAL_DOCUMENT_TOO_LONG")
        exchange.assert_not_called()


class RouterOpenLaneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.coordinator = Mock(); self.coordinator.request.side_effect = AssertionError("NO COORDINATOR")

    def tearDown(self):
        self.tmp.cleanup()

    def test_open_lane_answers_when_plugged_and_granted(self):
        exchange = fake_exchange()
        lane = OpenLocalLane(self.tmp.name, exchange=exchange, clock=lambda: NOW)
        lane.grant(5, 10, (NOW + timedelta(hours=5)).isoformat())
        router = RouterBridge(self.coordinator, principal="alice", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("What is the capital of France?"))
        value = json.loads(wire)
        self.assertTrue(value["choices"][0]["message"]["content"].startswith("UNCHECKED LOCAL ANSWER"))
        self.assertEqual(value["skarva"]["status"], "unchecked")
        # Calculations and external stay blocked; free text naming the command is not governed.
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("calc 2+2"))
        self.assertIn("LANE_NOT_ENABLED_ORDINARY", wire.decode())
        self.assertEqual(exchange.call_count, 1)

    def test_denied_principal_never_reaches_open_lane(self):
        exchange = fake_exchange()
        lane = OpenLocalLane(self.tmp.name, exchange=exchange, clock=lambda: NOW)
        router = RouterBridge(self.coordinator, principal="bob", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("What is the capital of France?"))
        self.assertIn("DENIED", wire.decode())
        exchange.assert_not_called()

    def test_without_allowance_router_blocks(self):
        lane = OpenLocalLane(self.tmp.name, exchange=fake_exchange(), clock=lambda: NOW)
        router = RouterBridge(self.coordinator, principal="alice", response_mode="json",
                              enabled={GOVERNED, OPEN_LOCAL}, open_lane=lane)
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("hello"))
        self.assertIn("OPEN_LOCAL_ALLOWANCE_REQUIRED", wire.decode())
