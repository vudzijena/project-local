"""Owner commands for the runner, kept here so they can be tested without starting the server.

renew_approvals: renews the workflow approval and, ONLY if the result is already approved, re-approves
  the same bytes (source, artifact and context hashes must equal the earlier approval). A draft is never
  approved by renewal, and a revoked result stays revoked. Expiry must be in the future and at most
  7 days ahead. Replaces the one-off `python -c` renewal used on 17 Nov.
revoke_result: marks a result revoked (existing Coordinator.revoke). A revoked result is never reused and
  is not replaced by a new model call; a new source revision is the only way to produce a new result.
abandon_stuck: closes a job left in_flight by a stopped runner (Ctrl+C or kill during the model call).
  Marks it unresolved with reason "abandoned after restart", stores no artifact and never calls the model.
  The same revision stays refused; a NEW revision can then run (it was blocked by
  OUTSTANDING_WORK_NO_REPLACEMENT). Use it with the runner stopped or idle.
"""
import json
from datetime import datetime, timezone

from . import meeting_coordinator as c

MAX_RENEWAL_SECONDS = 7 * 24 * 3600
WORKFLOW_CONFIRMATION = "I reviewed and approve this workflow"


def renew_approvals(app, actor, expires, job_id, *, now=None):
    now = now or app.clock()
    expiry = c.future(expires, now, maximum=MAX_RENEWAL_SECONDS)
    app.approve_workflow(actor, c.WORKFLOW_SHA, expiry, WORKFLOW_CONFIRMATION)
    with app.database() as db:
        row = db.execute("SELECT state, approval FROM jobs WHERE id=?", (job_id,)).fetchone()
    outcome = {"workflow_expires": expiry, "result_id": job_id, "result_status": row["state"] if row else None, "result_renewed": False}
    if row is None:  # workflow renewed; nothing to re-approve yet (e.g. before a new revision is run)
        outcome["reason"] = "NO_RESULT_FOR_REVISION"
        return outcome
    if row["state"] != "approved":
        outcome["reason"] = "ONLY_APPROVED_RESULTS_ARE_RENEWED"
        return outcome
    previous = json.loads(row["approval"])
    review = app.review(actor, job_id)
    current = {"source_sha": review["source_sha256"], "artifact_sha": review["artifact_sha256"], "context_sha": review["context_sha"]}
    if any(previous.get(k) != v for k, v in current.items()):
        c.fail("REVIEWED_BYTES_OR_CONTEXT_CHANGED")
    app.approve(actor, job_id, expires=expiry, confirmation=c.CONFIRM_RESULT, **current)
    outcome.update(result_renewed=True, result_expires=expiry, artifact_sha256=current["artifact_sha"])
    return outcome


def revoke_result(app, actor, job_id):
    return app.revoke(actor, job_id)


ABANDON_REASON = "abandoned after restart"


def abandon_stuck(app, actor, job_id):
    c.permission(actor)
    c.request_id(job_id)
    with app.database() as db, app.transaction(db):
        row = db.execute("SELECT state FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            c.fail("RESULT_NOT_FOUND")
        if row["state"] != "in_flight":
            c.fail("ONLY_IN_FLIGHT_JOBS_ARE_ABANDONED")
        db.execute("UPDATE jobs SET state='unresolved',reason=? WHERE id=? AND state='in_flight'", (ABANDON_REASON, job_id))
        app.event(db, "job_abandoned", job_id, reason=ABANDON_REASON, retry=False, artifact="NONE", worker_cessation="UNKNOWN")
    return {"id": job_id, "status": "unresolved", "reason": ABANDON_REASON, "model_calls": 0}
