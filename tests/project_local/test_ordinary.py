"""Ordinary (calculator) lane checks. No model, network or file access."""
import json
from unittest.mock import Mock
import unittest

from src.project_local.anythingllm_bridge import MODEL_ALIAS
from src.project_local.app import Blocked
from src.project_local.ordinary import calculate, LABEL
from src.project_local.router import RouterBridge, GOVERNED, ORDINARY, OPEN_LOCAL


def body(text):
    return json.dumps({"model": MODEL_ALIAS, "messages": [{"role": "user", "content": text}], "stream": False}).encode()


class CalculateTests(unittest.TestCase):
    def test_precedence_and_parentheses(self):
        self.assertEqual(calculate("calc 2+2*3"), LABEL + "2+2*3 = 8")
        self.assertEqual(calculate("(4 + 5) / 3"), LABEL + "(4 + 5) / 3 = 3")
        self.assertEqual(calculate("10 / 4"), LABEL + "10 / 4 = 2.5")
        self.assertEqual(calculate("-3 + 2**3"), LABEL + "-3 + 2**3 = 5")
        self.assertEqual(calculate("17 % 5"), LABEL + "17 % 5 = 2")

    def refused(self, text, code):
        with self.assertRaises(Blocked) as caught:
            calculate(text)
        self.assertEqual(caught.exception.code, code)

    def test_refusals(self):
        self.refused("1/0", "CALC_DIVISION_BY_ZERO")
        self.refused("9**999", "CALC_EXPONENT_TOO_LARGE")
        self.refused("10**10*10**10", "CALC_RESULT_OUT_OF_RANGE")
        self.refused("2026-11-17", "CALC_LOOKS_LIKE_A_DATE")
        self.refused("17/11/2026", "CALC_LOOKS_LIKE_A_DATE")
        self.assertEqual(calculate("calc 10-4-2"), LABEL + "10-4-2 = 4")
        self.refused("__import__('os')", "CALC_NOT_PLAIN_ARITHMETIC")
        self.refused("(-8)**0.5", "CALC_RESULT_OUT_OF_RANGE")
        self.refused("1" * 201, "CALC_INPUT_LIMIT")

    def test_float_overflow_is_refused_not_crashed(self):
        self.refused("1000000000000000.0**100", "CALC_RESULT_OUT_OF_RANGE")
        self.refused("calc 1e15**50", "CALC_RESULT_OUT_OF_RANGE")


class RouterOrdinaryTests(unittest.TestCase):
    def test_router_answers_calculation_without_any_model(self):
        coordinator = Mock(); coordinator.request.side_effect = AssertionError("NO COORDINATOR")
        open_lane = Mock(); open_lane.answer.side_effect = AssertionError("NO MODEL")
        router = RouterBridge(coordinator, principal="alice", response_mode="json",
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL}, open_lane=open_lane)
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("calc 2+2*3"))
        value = json.loads(wire)
        self.assertEqual(value["choices"][0]["message"]["content"], LABEL + "2+2*3 = 8")
        self.assertEqual(value["skarva"]["status"], "calculated")
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("1/0"))
        self.assertIn("CALC_DIVISION_BY_ZERO", wire.decode())
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("1000000000000000.0**100"))
        self.assertIn("Blocked: CALC_RESULT_OUT_OF_RANGE", wire.decode())  # was an uncaught OverflowError (no reply)

    def test_calculator_stays_off_unless_enabled(self):
        router = RouterBridge(Mock(), principal="alice", response_mode="json")
        _, _, wire = router.handle("POST", "/v1/chat/completions", body("calc 2+2*3"))
        self.assertIn("LANE_NOT_ENABLED_ORDINARY", wire.decode())
