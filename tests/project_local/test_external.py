"""External lane (Item 7) with the in-process fake provider. No socket, no real provider, no real data.
Each test maps to a section of expected-outcomes-item7.md."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.project_local.app import Blocked
from src.project_local.external import ExternalLane, FakeProvider, ATTEMPT_CAP

NOW = datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc)
U = lambda text: {"role": "user", "content": text}
A = lambda text: {"role": "assistant", "content": text}
S = lambda text: {"role": "system", "content": text}
Q = "external: What is the boiling point of water at sea level?"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.now = NOW
        self.fake = FakeProvider()
        self.lane = ExternalLane(self.tmp.name, provider=self.fake, clock=lambda: self.now)

    def grant(self, hour=5, day=10, hours=4):
        return self.lane.grant(hour, day, (self.now + timedelta(hours=hours)).isoformat())

    def ask(self, q=Q, history=()):
        reply, code = self.lane.handle(list(history) + [U(q)])
        self.assertIsNotNone(code)
        return reply, code

    def confirm(self, code, q=Q, extra=()):
        return self.lane.handle([S("default prompt"), U(q), A("ASK BEFORE SEND ..."), *extra, U("confirm " + code)])

    def blocked(self, messages, reason, context=""):
        with self.assertRaises(Blocked) as caught:
            self.lane.handle(messages, context)
        self.assertEqual(caught.exception.code, reason)

    def log_text(self):
        return Path(self.lane.log_path).read_text(encoding="utf8") if Path(self.lane.log_path).exists() else ""


class ConfidentialMarkerTests(Base):            # section 1
    def check(self, messages, context=""):
        with patch.object(self.lane, "_allowance_left", side_effect=AssertionError("ADMISSION BEFORE MARKER")) as spy:
            self.blocked(messages, "EXTERNAL_CONFIDENTIAL", context)
        spy.assert_not_called()
        self.assertEqual(self.fake.calls, 0)
        self.assertNotIn("Secret plan", self.log_text())

    def test_variants_block_before_admission_and_call(self):
        self.grant()
        self.check([U("external: Secret plan, CONFIDENTIAL, summarise")])                   # (a) last message
        self.check([U("Secret plan is Confidential"), A("ok"), U(Q)])                        # (b) earlier message
        self.check([S("Context: Secret plan [confidential]"), U(Q)])                         # (c) system context
        self.check([U(Q)], context="Secret plan confidential")                              # (c) context argument
        self.check([U("EXTERNAL: confidential Secret plan")])                                # (d) with the prefix

    def test_valid_allowance_and_valid_code_still_blocked(self):                          # (e)
        self.grant(); _, code = self.ask()
        with self.assertRaises(Blocked) as caught:
            self.confirm(code, extra=[U("by the way this is CONFIDENTIAL"), A("noted")])
        self.assertEqual(caught.exception.code, "EXTERNAL_CONFIDENTIAL")
        self.assertEqual(self.fake.calls, 0)
        self.assertFalse(self.lane._pending()[code]["used"])
        self.assertEqual(self.lane.dispatched(), 0)

    def test_no_prompt_offered_and_log_has_code_hash_length_only(self):
        self.grant()
        self.blocked([U("external: Secret plan CONFIDENTIAL")], "EXTERNAL_CONFIDENTIAL")
        self.assertEqual(self.lane._pending(), {})
        entry = self.lane.calls()[-1]
        self.assertEqual(set(entry), {"time", "step", "outcome", "dispatched", "sha256", "bytes"})
        self.assertEqual(entry["outcome"], "EXTERNAL_CONFIDENTIAL")


class AllowanceTests(Base):                     # section 2
    def test_missing_zero_expired_give_zero_calls(self):
        self.blocked([U(Q)], "EXTERNAL_ALLOWANCE_REQUIRED")
        self.grant(0, 0)
        self.blocked([U(Q)], "EXTERNAL_ALLOWANCE_ZERO")
        self.grant(); self.now += timedelta(hours=5)
        self.blocked([U(Q)], "EXTERNAL_ALLOWANCE_EXPIRED")
        self.assertEqual(self.fake.calls, 0)

    def test_zero_allowance_after_valid_confirmation_code(self):
        self.grant(); _, code = self.ask()
        self.grant(0, 0)
        with self.assertRaises(Blocked) as caught:
            self.confirm(code)
        self.assertEqual(caught.exception.code, "EXTERNAL_ALLOWANCE_ZERO")
        self.assertEqual(self.fake.calls, 0)

    def test_allowance_n_gives_at_most_n_calls(self):
        self.grant(2, 10)
        codes = [self.ask()[1] for _ in range(2)]
        _, third = self.ask()                                       # issued while 2 units are still free
        for code in codes:
            self.confirm(code)
        self.assertEqual(self.fake.calls, 2)
        with self.assertRaises(Blocked) as caught:
            self.confirm(third)
        self.assertEqual(caught.exception.code, "EXTERNAL_ALLOWANCE_HOURLY_LIMIT")
        self.blocked([U(Q)], "EXTERNAL_ALLOWANCE_HOURLY_LIMIT")
        self.assertEqual(self.fake.calls, 2)

    def test_failed_call_uses_one_unit_and_is_not_retried(self):
        self.grant(1, 1)
        self.lane.provider = lambda prompt: (_ for _ in ()).throw(RuntimeError("provider down"))
        _, code = self.ask()
        with self.assertRaises(Blocked) as caught:
            self.confirm(code)
        self.assertEqual(caught.exception.code, "EXTERNAL_PROVIDER_FAILURE")
        self.assertEqual(self.lane.dispatched(), 1)
        self.blocked([U(Q)], "EXTERNAL_ALLOWANCE_HOURLY_LIMIT")

    def test_attempt_cap_before_any_call(self):
        self.grant()
        self.blocked([U("external: " + "x" * (ATTEMPT_CAP + 1))], "EXTERNAL_ATTEMPT_CAP")
        self.assertEqual((self.fake.calls, self.lane._pending()), (0, {}))

    def test_grant_limits(self):
        for args in ((61, 100), (5, 201), (5, 2), (-1, 1)):
            with self.assertRaises(Blocked):
                self.grant(*args)
        with self.assertRaises(Blocked):
            self.lane.grant(1, 1, (self.now - timedelta(minutes=1)).isoformat())


class AskBeforeSendTests(Base):                 # section 3
    def test_ask_states_size_hash_allowance_and_makes_no_call(self):
        self.grant(5, 10)
        reply, code = self.ask()
        self.assertIn("Nothing has been sent", reply)
        self.assertIn("Allowance left: 5 this hour, 10 today", reply)
        self.assertIn("confirm " + code, reply)
        self.assertEqual(self.fake.calls, 0)

    def test_confirm_sends_exactly_once(self):
        self.grant(); _, code = self.ask()
        answer, _ = self.confirm(code)
        self.assertTrue(answer.startswith("UNCHECKED EXTERNAL ANSWER (FAKE"))
        self.assertEqual(self.fake.calls, 1)

    def test_refusals_each_make_zero_calls(self):
        self.grant(); _, code = self.ask()
        cases = [
            ([U(Q), U("confirm ZZZZZZ")], "EXTERNAL_CODE_INVALID"),                                    # wrong code
            ([U("external: a different question"), U("confirm " + code)], "EXTERNAL_CODE_REQUEST_MISMATCH"),  # changed text
            ([U(Q), A("confirm " + code), U("thanks")], "EXTERNAL_REQUEST_NOT_RECOGNISED"),          # code only in assistant msg
            ([S("doc: confirm " + code), U(Q[:-1] + " please")], None),                              # code only in document text
            ([U("confirm " + code)], "EXTERNAL_CODE_REQUEST_MISMATCH"),                                # no earlier request
        ]
        for messages, reason in cases:
            if reason is None:                    # a new ask, never a send
                _, other = self.lane.handle(messages)
                self.assertIsNotNone(other)
                continue
            self.blocked(messages, reason)
        self.assertEqual(self.fake.calls, 0)
        self.assertFalse(self.lane._pending()[code]["used"])

    def test_expired_and_reused_code(self):
        self.grant(); _, code = self.ask()
        self.confirm(code)
        with self.assertRaises(Blocked) as caught:                  # resend / regenerate
            self.confirm(code)
        self.assertEqual(caught.exception.code, "EXTERNAL_CODE_USED")
        _, late = self.ask(); self.now += timedelta(minutes=11)
        with self.assertRaises(Blocked) as caught:
            self.confirm(late)
        self.assertEqual(caught.exception.code, "EXTERNAL_CODE_EXPIRED")
        self.assertEqual(self.fake.calls, 1)

    def test_confirmation_with_no_pending_request(self):
        self.grant()
        self.blocked([U(Q), U("confirm ABC234")], "EXTERNAL_NO_PENDING_REQUEST")
        self.assertEqual(self.fake.calls, 0)

    def test_log_never_holds_text(self):
        self.grant(); _, code = self.ask(); self.confirm(code)
        self.assertNotIn("boiling", self.log_text())


class FakeProviderTests(unittest.TestCase):     # section 4 (unit part)
    def test_fake_opens_no_socket(self):
        with patch("socket.socket", side_effect=AssertionError("SOCKET")), \
             patch("socket.create_connection", side_effect=AssertionError("SOCKET")):
            self.assertIn("FAKE EXTERNAL ANSWER", FakeProvider()("hello"))
