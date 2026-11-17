"""Open-local lane checks. Fake exchange only: no Ollama, socket or real model is contacted."""
import json
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.app import Blocked
from src.project_local.open_local import OpenLocalLane, LABEL, MODEL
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
