"""Per-run request cap. Pure logic: no server, socket, model or state folder."""
import unittest

from src.project_local.runner_limits import RunCap, REQUEST_CAP


class RunCapTests(unittest.TestCase):
    def test_lifetime_total_does_not_block_a_new_run(self):
        cap = RunCap(stored_at_start=1500)          # old rule: 1500 >= 1000 -> every request 429
        self.assertTrue(cap.allow(1500))
        self.assertEqual(cap.used(1500), 0)

    def test_cap_applies_within_one_run(self):
        cap = RunCap(stored_at_start=1500, limit=3)
        self.assertTrue(cap.allow(1502))
        self.assertFalse(cap.allow(1503))

    def test_default_limit_and_reset_state(self):
        self.assertEqual(REQUEST_CAP, 1000)
        cap = RunCap(stored_at_start=10)
        self.assertTrue(cap.allow(0))               # state reset during a run: never negative
        self.assertFalse(cap.allow(10 + REQUEST_CAP))
