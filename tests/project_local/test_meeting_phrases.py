"""Fixed meeting phrases and tolerant exact command (30 Nov 2026, owner decision, change (c)).
Spaces at the start/end are trimmed and case is ignored. "meeting <id> revision <n>" keeps rule
exact-meeting-command. "summarise meeting <id>", "summarize meeting <id>", "meeting summary <id>" go to the governed
lane for the LATEST registered revision (rule fixed-meeting-phrase). No extra inner spaces, no trailing full stop.
Free text mentioning a meeting stays OPEN_LOCAL. Real coordinator on a temporary store with a fake wire: no model,
socket or real provider is contacted."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from src.project_local import meeting_coordinator as c
from src.project_local.anythingllm_bridge import MODEL_ALIAS, meeting_text
from src.project_local.app import Blocked
from src.project_local.router import RouterBridge, classify, GOVERNED, EXTERNAL, ORDINARY, OPEN_LOCAL
from tests.project_local.test_anythingllm_integration import Counter, FakeWire, FACTS, RUBRIC, TEXT

PHRASE, COMMAND = "fixed-meeting-phrase", "exact-meeting-command"
TEXT2 = TEXT.replace("240 units", "260 units")
TEXT3 = TEXT.replace("240 units", "280 units")
GOVERNED_ROWS = {  # expected-outcomes C1-C6, C16-C18
    "summarise meeting planning": PHRASE, "summarize meeting planning": PHRASE, "meeting summary planning": PHRASE,
    "Summarise Meeting Planning": PHRASE, "   summarize meeting planning   ": PHRASE,
    "  MEETING SUMMARY PLANNING": PHRASE, "meeting planning revision 1": COMMAND,
    "Meeting Planning Revision 1": COMMAND, "  meeting planning revision 1  ": COMMAND,
}
OPEN_ROWS = [  # expected-outcomes C7-C9, C11-C15, C19-C20, plus near misses
    "summarise  meeting planning", "summarise meeting planning.", "meeting summary  planning",
    "Can you summarise the meeting about planning?", "What was decided in the planning meeting?",
    "meeting summary planning please", "summary of meeting planning", "meeting", "meeting planning  revision 1",
    "meeting planning revision 1.", "summarise meeting", "summarise meeting 2planning", "summarise meeting plan ning",
    "please summarise meeting planning", "summarise meeting planning\n", "\tsummarise meeting planning",
    "summarise meeting Kitchen",   # Kelvin sign would lower() to an ASCII "k": refused (ASCII only)
    "/meeting", "/meeting planning",   # B0: no Skarva-side slash command
]


class ClassifyTests(unittest.TestCase):
    def test_governed_rows(self):
        for text, rule in GOVERNED_ROWS.items():
            with self.subTest(text=text):
                self.assertEqual(classify(text), (GOVERNED, rule))

    def test_open_local_rows(self):
        for text in OPEN_ROWS:
            with self.subTest(text=text):
                self.assertEqual(classify(text), (OPEN_LOCAL, "default-open-local"))

    def test_other_lanes_unchanged(self):  # C21
        self.assertEqual(classify("2+3"), (ORDINARY, "arithmetic"))
        self.assertEqual(classify("external: hello"), (EXTERNAL, "external-prefix"))
        self.assertEqual(classify("yes ABC123"), (EXTERNAL, "external-yes"))   # router then: yes-without-issued-code

    def test_parser_returns_id_in_lower_case_and_revision(self):
        self.assertEqual(meeting_text(" Meeting Summary Planning-2 "), (PHRASE, "planning-2", None))
        self.assertEqual(meeting_text("MEETING PLANNING REVISION 12"), (COMMAND, "planning", 12))
        self.assertIsNone(meeting_text("meeting planning revision 0"))
        self.assertIsNone(meeting_text(None))


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        parent = c.DEVELOPMENT / "fake-tests"
        parent.mkdir(parents=True, exist_ok=True)
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="SIMULATED-", dir=parent))).resolve()
        self.wire = FakeWire()
        self.now = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
        self.app = c.Coordinator(self.root, exchange=self.wire, counter=Counter(), clock=lambda: self.now)
        for name in ("socket.socket", "socket.create_connection", "socket.getaddrinfo", "http.client.HTTPConnection"):
            guard = self.enterContext(patch(name, side_effect=AssertionError("REAL NETWORK FORBIDDEN")))
            self.addCleanup(guard.assert_not_called)
        self.log = os.path.join(str(self.root), "decisions.jsonl")
        self.open_lane = Mock(); self.open_lane.answer.return_value = "UNCHECKED LOCAL ANSWER"
        self.register(1, TEXT)
        self.app.approve_workflow("alice", c.WORKFLOW_SHA, (self.now + timedelta(hours=1)).isoformat(),
                                  "I reviewed and approve this workflow")

    def register(self, revision, text):
        self.app.register("alice", "planning", revision, lambda: text.encode("utf8"), RUBRIC,
                          synthetic_confirmation="Reviewed synthetic non-confidential input")

    def authorize(self, revision):
        intent = self.app.intent_review("alice", "planning", revision)["request_id"]
        self.app.authorize("alice", intent, "planning", revision, (self.now + timedelta(minutes=29)).isoformat(),
                           c.POLICY.get("authorize_confirmation", "Authorize one SIMULATED extraction"))

    def approve(self, revision):
        identifier = c.intent_identity("alice", "planning", revision)
        review = self.app.review("alice", identifier)
        self.app.approve("alice", identifier, source_sha=review["source_sha256"], artifact_sha=review["artifact_sha256"],
                         context_sha=review["context_sha"], expires=(self.now + timedelta(minutes=45)).isoformat(),
                         confirmation=c.CONFIRM_RESULT)

    def send(self, text, principal="alice"):
        router = RouterBridge(self.app, principal=principal, response_mode="json", log_path=self.log,
                              enabled={GOVERNED, ORDINARY, OPEN_LOCAL}, open_lane=self.open_lane)
        wire = router.handle("POST", "/v1/chat/completions", json.dumps(
            {"model": MODEL_ALIAS, "messages": [{"role": "user", "content": text}], "stream": False}).encode())[2]
        value = json.loads(wire)
        return value["choices"][0]["message"]["content"], value["skarva"]

    def entries(self):
        with open(self.log, encoding="utf8") as f:
            return [json.loads(line) for line in f]

    def two_approved_revisions(self):
        self.authorize(1)
        _, first = self.send("meeting planning revision 1")
        self.approve(1)
        self.register(2, TEXT2); self.authorize(2)
        self.wire.response["response"] = json.dumps(dict(FACTS, budget="Nora approved 260 units."))
        _, second = self.send("summarise meeting planning")           # latest = revision 2: one new model call
        self.assertEqual((second["status"], len(self.wire.requests)), ("draft", 2))
        self.approve(2)
        return first, second

    def test_phrases_return_the_latest_revision_with_no_new_model_call(self):
        first, second = self.two_approved_revisions()
        self.assertNotEqual(first["artifact_sha256"], second["artifact_sha256"])
        for text, rule in GOVERNED_ROWS.items():
            if rule != PHRASE:
                continue
            with self.subTest(text=text):
                content, state = self.send(text)
                self.assertEqual((state["status"], state["artifact_sha256"]), ("reused", second["artifact_sha256"]))
                self.assertIn("260 units", content)
                self.assertEqual(self.entries()[-1]["rule"], PHRASE)
        self.assertEqual(len(self.wire.requests), 2)
        self.open_lane.answer.assert_not_called()

    def test_exact_command_keeps_its_behaviour_with_capitals_and_outer_spaces(self):
        _, second = self.two_approved_revisions()
        for text in ("meeting planning revision 2", "Meeting Planning Revision 2", "  MEETING PLANNING REVISION 2  "):
            _, state = self.send(text)
            self.assertEqual((state["status"], state["artifact_sha256"]), ("reused", second["artifact_sha256"]))
            self.assertEqual(self.entries()[-1]["rule"], COMMAND)
        # Unchanged coordinator rule: an older revision is superseded once a newer one is registered.
        _, state = self.send("Meeting Planning Revision 1")
        self.assertEqual(state["reason"], "SOURCE_SUPERSEDED")
        self.assertEqual(len(self.wire.requests), 2)

    def test_latest_is_read_at_request_time(self):  # C22
        self.two_approved_revisions()
        self.register(3, TEXT3); self.authorize(3)
        self.wire.response["response"] = json.dumps(dict(FACTS, budget="Nora approved 280 units."))
        content, state = self.send("Meeting Summary Planning")
        self.assertEqual(state["status"], "draft"); self.assertIn("280 units", content)
        self.assertEqual(len(self.wire.requests), 3)

    def test_unregistered_meeting_is_governed_and_blocked_without_a_model_call(self):  # C10
        content, state = self.send("summarise meeting gardening")
        self.assertEqual(state["reason"], "SOURCE_NOT_REGISTERED")
        self.assertTrue(content.startswith("Blocked: SOURCE_NOT_REGISTERED."))
        self.assertEqual((self.entries()[-1]["lane"], self.entries()[-1]["rule"]), (GOVERNED, PHRASE))
        self.assertEqual((len(self.wire.requests), self.app.source_reads), (0, 0))
        self.open_lane.answer.assert_not_called()

    def test_phrase_without_transport_approval_is_refused_not_sent(self):
        self.register(2, TEXT2)   # latest = 2, never authorized
        _, state = self.send("summarize meeting planning")
        self.assertEqual(state["reason"], "TRANSPORT_APPROVAL_REQUIRED")
        self.assertEqual(len(self.wire.requests), 0)

    def test_free_text_goes_to_open_local(self):
        for text in ("summarise meeting planning.", "Can you summarise the meeting about planning?"):
            content, state = self.send(text)
            self.assertEqual(state["lane"], OPEN_LOCAL)
        self.assertEqual((self.open_lane.answer.call_count, len(self.wire.requests)), (2, 0))

    def test_log_holds_no_text_and_permission_comes_first(self):
        self.send("summarise meeting planning")
        with open(self.log, encoding="utf8") as f:
            self.assertNotIn("planning", f.read())
        with patch.object(self.app, "latest_revision", side_effect=AssertionError("LOOKUP BEFORE PERMISSION")):
            _, state = self.send("summarise meeting planning", principal="bob")
        self.assertEqual(state["reason"], "DENIED")
        with self.assertRaises(Blocked):
            self.app.latest_revision("bob", "planning")
        self.assertEqual(self.app.latest_revision("alice", "planning"), 1)


if __name__ == "__main__":
    unittest.main()
