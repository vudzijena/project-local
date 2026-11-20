"""Owner runner commands renew-approvals and revoke. Fake wire only: no Ollama, socket or real model."""
from datetime import timedelta
import unittest
import uuid

from src.project_local.app import Blocked
from src.project_local.runner_commands import renew_approvals, revoke_result
from tests.project_local import test_anythingllm_integration as base


class RunnerCommandTests(unittest.TestCase):
    # Same fake-wire fixture as the integration tests (helpers reused, tests not duplicated).
    setUp = base.IntegrationTests.setUp
    register = base.IntegrationTests.register
    workflow = base.IntegrationTests.workflow
    authorize = base.IntegrationTests.authorize
    prepare = base.IntegrationTests.prepare
    draft = base.IntegrationTests.draft
    approve = base.IntegrationTests.approve

    def reuse(self):
        return self.app.request("alice", str(uuid.uuid4()), "planning", 1)

    def test_renewal_extends_workflow_and_approved_result_without_model_call(self):
        draft = self.draft(); self.approve(draft)
        result = renew_approvals(self.app, "alice", (self.now + timedelta(days=2)).isoformat(), draft["id"])
        self.assertTrue(result["result_renewed"])
        self.now += timedelta(hours=3)          # past the original 1 h workflow / 45 min result approvals
        self.assertEqual(self.reuse()["status"], "reused")
        self.assertEqual(len(self.wire.requests), 1)

    def test_renewal_limits(self):
        draft = self.draft(); self.approve(draft)
        for expiry in (self.now + timedelta(days=8), self.now - timedelta(minutes=1)):
            with self.assertRaises(Blocked):
                renew_approvals(self.app, "alice", expiry.isoformat(), draft["id"])
        with self.assertRaises(Blocked):
            renew_approvals(self.app, "bob", (self.now + timedelta(days=1)).isoformat(), draft["id"])

    def test_renewal_never_approves_a_draft(self):
        draft = self.draft()
        result = renew_approvals(self.app, "alice", (self.now + timedelta(days=1)).isoformat(), draft["id"])
        self.assertEqual((result["result_status"], result["result_renewed"]), ("draft", False))
        with self.assertRaises(Blocked):
            self.reuse()
        self.assertEqual(len(self.wire.requests), 1)

    def test_revoked_result_not_reused_not_replaced_and_not_renewed(self):
        draft = self.draft(); self.approve(draft)
        self.assertEqual(revoke_result(self.app, "alice", draft["id"])["status"], "revoked")
        with self.assertRaises(Blocked) as caught:
            self.reuse()
        self.assertEqual(caught.exception.code, "PRIOR_WORK_REVIEW_REQUIRED")
        result = renew_approvals(self.app, "alice", (self.now + timedelta(days=1)).isoformat(), draft["id"])
        self.assertEqual((result["result_status"], result["result_renewed"]), ("revoked", False))
        with self.assertRaises(Blocked):
            self.reuse()
        self.assertEqual(len(self.wire.requests), 1)   # one original call; no replacement call

    def test_renewal_before_any_result_renews_workflow_only(self):
        self.register()
        result = renew_approvals(self.app, "alice", (self.now + timedelta(days=1)).isoformat(), str(uuid.uuid4()))
        self.assertEqual((result["result_status"], result["result_renewed"], result["reason"]), (None, False, "NO_RESULT_FOR_REVISION"))
        self.authorize()                     # workflow approval is valid again, so a new run can be authorized
        self.assertFalse(self.wire.requests)
