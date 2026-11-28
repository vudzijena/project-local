"""Owner runner commands renew-approvals, revoke and abandon-stuck. Fake wire only: no Ollama, socket or real model."""
from datetime import timedelta
import unittest
import uuid

from src.project_local.app import Blocked
from src.project_local.runner_commands import renew_approvals, revoke_result, abandon_stuck, ABANDON_REASON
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

    # abandon-stuck. A stop during the model call is simulated by the fake wire raising KeyboardInterrupt,
    # which (like Ctrl+C) is not caught by the coordinator, so the job stays in_flight.
    def stuck(self):
        intent = self.prepare()
        self.wire.error = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.app.request("alice", intent, "planning", 1)
        self.wire.error = None
        return intent

    def job(self, job_id):
        with self.app.database() as db:
            return db.execute("SELECT state, artifact, reason, dispatches, responses FROM jobs WHERE id=?", (job_id,)).fetchone()

    def blocked(self, *args):
        with self.assertRaises(Blocked) as caught:
            self.app.request("alice", *args)
        return caught.exception.code

    def new_revision(self, revision=2):
        self.register(revision=revision)
        return self.authorize(revision=revision)

    def test_stop_leaves_in_flight_and_blocks_new_revision_without_abandon(self):
        intent = self.stuck()
        self.assertEqual(tuple(self.job(intent)), ("in_flight", None, None, 1, 0))
        self.assertEqual(self.blocked(intent, "planning", 1), "PRIOR_WORK_REVIEW_REQUIRED")
        second = self.new_revision()
        self.assertEqual(self.blocked(second, "planning", 2), "OUTSTANDING_WORK_NO_REPLACEMENT")
        self.assertEqual(len(self.wire.requests), 1)

    def test_abandon_stuck_unblocks_new_revision_only(self):
        intent = self.stuck()
        result = abandon_stuck(self.app, "alice", intent)
        self.assertEqual((result["status"], result["reason"], result["model_calls"]), ("unresolved", ABANDON_REASON, 0))
        self.assertEqual(tuple(self.job(intent)), ("unresolved", None, ABANDON_REASON, 1, 0))
        self.assertEqual(len(self.wire.requests), 1)        # abandoning made no model call
        self.assertEqual(self.blocked(intent, "planning", 1), "PRIOR_WORK_REVIEW_REQUIRED")
        self.assertEqual(self.blocked(str(uuid.uuid4()), "planning", 1), "PRIOR_WORK_REVIEW_REQUIRED")
        second = self.new_revision()
        self.assertEqual(self.app.request("alice", second, "planning", 2)["status"], "draft")
        self.assertEqual(len(self.wire.requests), 2)        # exactly one call for the new revision
        self.assertEqual(self.blocked(intent, "planning", 1), "SOURCE_SUPERSEDED")
        self.assertEqual(tuple(self.job(intent)), ("unresolved", None, ABANDON_REASON, 1, 0))
        with self.app.database() as db:
            kinds = [r[0] for r in db.execute("SELECT kind FROM events WHERE job_id=? ORDER BY seq", (intent,))]
        self.assertEqual(kinds.count("job_abandoned"), 1)
        self.assertNotIn("draft_checked", kinds)

    def test_abandon_stuck_refusals(self):
        intent = self.stuck()
        with self.assertRaises(Blocked) as caught:
            abandon_stuck(self.app, "bob", intent)
        self.assertEqual(caught.exception.code, "DENIED")
        self.assertEqual(self.job(intent)["state"], "in_flight")
        with self.assertRaises(Blocked) as caught:
            abandon_stuck(self.app, "alice", str(uuid.uuid4()))
        self.assertEqual(caught.exception.code, "RESULT_NOT_FOUND")
        abandon_stuck(self.app, "alice", intent)
        with self.assertRaises(Blocked) as caught:          # already abandoned: not abandoned twice
            abandon_stuck(self.app, "alice", intent)
        self.assertEqual(caught.exception.code, "ONLY_IN_FLIGHT_JOBS_ARE_ABANDONED")
        self.assertEqual(len(self.wire.requests), 1)

    def test_abandon_stuck_never_touches_a_draft_or_approved_result(self):
        draft = self.draft()
        with self.assertRaises(Blocked) as caught:
            abandon_stuck(self.app, "alice", draft["id"])
        self.assertEqual(caught.exception.code, "ONLY_IN_FLIGHT_JOBS_ARE_ABANDONED")
        self.approve(draft)
        with self.assertRaises(Blocked):
            abandon_stuck(self.app, "alice", draft["id"])
        self.assertEqual(self.reuse()["status"], "reused")
        self.assertEqual(len(self.wire.requests), 1)
