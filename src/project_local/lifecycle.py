"""Fixed metadata-only Qwen2.5 context. No dispatch/claim/transport methods."""

import json

from .app import Blocked, SOURCE_SHA256, expiry
from . import ollama


class Qwen25Context:
    name = "live-ollama-loopback-v1"

    def request_model(self):
        return ollama.release_model(ollama.QWEN25_RELEASE_ID)[0]

    def request_options(self):
        return ollama.release_options(ollama.QWEN25_RELEASE_ID)

    def provenance(self):
        return ollama.release_provenance(ollama.QWEN25_RELEASE_ID)


def check_context(app, actor, request_id):
    app.permission(actor)
    target = app.row(actor, request_id)
    rows = app.db.execute("SELECT actor,status,binding FROM requests").fetchall()
    expected = app.binding(actor, b"")  # Identity calculation, no protected read.
    expected["source_sha256"] = SOURCE_SHA256
    for row in rows:
        if row["status"] == "in_flight":
            raise Blocked("In-flight state conflict; no startup recovery performed.")
        if row["actor"] != actor or json.loads(row["binding"]) != expected:
            raise Blocked("Stored release/model/provenance context mismatch.")
    if target["status"] == "approved":
        approval = json.loads(target["approval"]) if target["approval"] else None
        if (not approval or any(approval.get(k) != v for k, v in expected.items()) or
                approval.get("approver") != actor or expiry(approval["expires"]) <= app.clock()):
            raise Blocked("Approval expired or its context is invalid.")
    elif target["status"] == "draft" and target["approval"] is not None:
        raise Blocked("Conflicting draft/approval state.")
    return target


def check_review(app, row, review):
    if review["source_sha256"] != SOURCE_SHA256:
        raise Blocked("Source changed; review context invalidated.")
    if row["status"] == "approved":
        approval = json.loads(row["approval"]) if row["approval"] else None
        if (not approval or expiry(approval["expires"]) <= app.clock() or
                approval.get("artifact_sha256") != review["artifact_sha256"]):
            raise Blocked("Approval expired or artifact changed; review blocked.")
