"""External lane with ask-before-send (Item 7). Development: the provider is an IN-PROCESS FAKE.

Order for every external request, fixed (expected-outcomes-item7.md):
1. Confidential marker, checked case-insensitively in ALL messages (every role, every turn) and in any
   context, BEFORE allowance, cap or confirmation. Hit -> EXTERNAL_CONFIDENTIAL, no prompt, no call,
   no allowance unit. Fixture test only: NOT a privacy-isolation claim.
2. `external: <question>`: per-attempt cap (prompt bytes), allowance check, then a one-time code is
   issued, bound to SHA-256 of the question. No call.
3. `confirm <code>` as the LAST user message: the code must exist, be unused and unexpired, and the most
   recent earlier `external:` question in the conversation must hash to the bound value. The code is
   marked used BEFORE the call, so a resend/regenerate cannot cause a second call. Allowance is checked
   again and one unit is used before the call; a failed call still uses its unit. One call, no retry.
- The allowance comes only from the owner command (grant); the chat cannot grant or widen it.
- Logs store reason codes, SHA-256 and byte lengths only, never text.
Contract values (proposed by Chat 5 on 23 Nov; MASTER/Chat 2 may change): marker "confidential",
per-attempt cap 6000 bytes, code 6 characters, valid 10 minutes.
"""
import hashlib
import json
import re
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .app import Blocked

MARKER = "confidential"
ATTEMPT_CAP = 6000                  # UTF-8 bytes of the prompt sent in one attempt
CODE_LIFETIME = timedelta(minutes=10)
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
PREFIX = "external:"
CONFIRM = re.compile(r"confirm\s+([A-Z0-9]{6})", re.IGNORECASE)
LABEL = "UNCHECKED EXTERNAL ANSWER (FAKE provider in Development; no real external service):\n\n"


def _fail(code):
    raise Blocked(code, code=code)


def _sha(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def contains_marker(messages, context=""):
    parts = [m.get("content") for m in messages if isinstance(m, dict)] + [context]
    return any(isinstance(p, str) and MARKER in p.lower() for p in parts)


def question_of(text):
    return text.strip()[len(PREFIX):].strip()


class FakeProvider:
    """In-process stand-in for a paid provider. Opens no socket; counts its own calls."""
    simulated = True

    def __init__(self):
        self.calls = 0

    def __call__(self, prompt):
        self.calls += 1
        return "FAKE EXTERNAL ANSWER for request %s (%d bytes)." % (_sha(prompt)[:12], len(prompt.encode("utf8")))


class ExternalLane:
    def __init__(self, state, *, provider, clock=None):
        self.state = Path(state)
        self.provider = provider
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    allowance_path = property(lambda self: self.state / "external-allowance.json")
    log_path = property(lambda self: self.state / "external-calls.jsonl")
    pending_path = property(lambda self: self.state / "external-pending.json")

    # ---- owner command ----
    def grant(self, per_hour, per_day, expires):
        per_hour, per_day = int(per_hour), int(per_day)
        expiry = datetime.fromisoformat(expires)
        if not (0 <= per_hour <= 60 and 0 <= per_day <= 200 and per_hour <= max(per_day, 0)):
            _fail("EXTERNAL_ALLOWANCE_INVALID")
        if expiry.tzinfo is None or expiry <= self.clock():
            _fail("EXTERNAL_ALLOWANCE_INVALID")
        value = {"per_hour": per_hour, "per_day": per_day, "expires": expiry.isoformat()}
        self._write(self.allowance_path, value)
        return value

    # ---- records ----
    def calls(self):
        if not self.log_path.exists():
            return []
        return [json.loads(line) for line in self.log_path.read_text(encoding="utf8").splitlines() if line]

    def dispatched(self):
        return sum(1 for c in self.calls() if c.get("dispatched"))

    def _write(self, path, value):
        self.state.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True), encoding="utf8")

    def _pending(self):
        return json.loads(self.pending_path.read_text(encoding="utf8")) if self.pending_path.exists() else {}

    def _record(self, step, outcome, text="", dispatched=False):
        data = text.encode("utf8")
        entry = {"time": self.clock().timestamp(), "step": step, "outcome": outcome, "dispatched": dispatched,
                 "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.log_path, "a", encoding="utf8") as log:
            log.write(json.dumps(entry, sort_keys=True) + "\n")

    def _refuse(self, step, code, text=""):
        self._record(step, code, text)
        _fail(code)

    # ---- allowance ----
    def _allowance_left(self):
        if not self.allowance_path.exists():
            _fail("EXTERNAL_ALLOWANCE_REQUIRED")
        allowance = json.loads(self.allowance_path.read_text(encoding="utf8"))
        now = self.clock()
        if datetime.fromisoformat(allowance["expires"]) <= now:
            _fail("EXTERNAL_ALLOWANCE_EXPIRED")
        if allowance["per_hour"] == 0 or allowance["per_day"] == 0:
            _fail("EXTERNAL_ALLOWANCE_ZERO")
        stamp = now.timestamp()
        made = [c["time"] for c in self.calls() if c.get("dispatched")]
        hour = allowance["per_hour"] - sum(1 for t in made if stamp - t < 3600)
        day = allowance["per_day"] - sum(1 for t in made if stamp - t < 86400)
        if hour <= 0:
            _fail("EXTERNAL_ALLOWANCE_HOURLY_LIMIT")
        if day <= 0:
            _fail("EXTERNAL_ALLOWANCE_DAILY_LIMIT")
        return hour, day

    # ---- entry point ----
    def handle(self, messages, context=""):
        last = messages[-1]["content"]
        if contains_marker(messages, context):                       # 1. before anything else
            self._refuse("marker", "EXTERNAL_CONFIDENTIAL", last)
        match = CONFIRM.fullmatch(last.strip())
        if match:
            return self._confirm(match.group(1).upper(), messages)
        if last.strip().lower().startswith(PREFIX):
            return self._ask(question_of(last))
        self._refuse("parse", "EXTERNAL_REQUEST_NOT_RECOGNISED", last)

    def _ask(self, question):
        if not question:
            self._refuse("ask", "EXTERNAL_EMPTY_QUESTION")
        size = len(question.encode("utf8"))
        if size > ATTEMPT_CAP:
            self._refuse("ask", "EXTERNAL_ATTEMPT_CAP", question)
        try:
            hour, day = self._allowance_left()
        except Blocked as error:
            self._refuse("ask", error.code, question)
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        expires = self.clock() + CODE_LIFETIME
        pending = {k: v for k, v in self._pending().items()
                   if datetime.fromisoformat(v["expires"]) > self.clock() - timedelta(days=1)}
        pending[code] = {"request_sha256": _sha(question), "bytes": size, "expires": expires.isoformat(), "used": False}
        self._write(self.pending_path, pending)
        self._record("ask", "CONFIRMATION_REQUESTED", question)
        return ("ASK BEFORE SEND. Nothing has been sent.\n"
                "Would send %d bytes (sha256 %s...) to the EXTERNAL provider (FAKE in Development).\n"
                "Allowance left: %d this hour, %d today.\n"
                "To send it once, reply with exactly: confirm %s  (valid 10 minutes, single use)."
                % (size, _sha(question)[:12], hour, day, code)), code

    def _confirm(self, code, messages):
        pending = self._pending()
        entry = pending.get(code)
        if not pending or entry is None:
            self._refuse("confirm", "EXTERNAL_NO_PENDING_REQUEST" if not pending else "EXTERNAL_CODE_INVALID")
        if entry["used"]:
            self._refuse("confirm", "EXTERNAL_CODE_USED")
        if datetime.fromisoformat(entry["expires"]) <= self.clock():
            self._refuse("confirm", "EXTERNAL_CODE_EXPIRED")
        earlier = [m["content"] for m in messages[:-1] if isinstance(m, dict) and m.get("role") == "user"
                   and isinstance(m.get("content"), str) and m["content"].strip().lower().startswith(PREFIX)]
        if not earlier or _sha(question_of(earlier[-1])) != entry["request_sha256"]:
            self._refuse("confirm", "EXTERNAL_CODE_REQUEST_MISMATCH")
        question = question_of(earlier[-1])
        try:
            self._allowance_left()
        except Blocked as error:
            self._refuse("confirm", error.code, question)
        entry["used"] = True                                           # single use, before the call
        self._write(self.pending_path, pending)
        self._record("confirm", "DISPATCH", question, dispatched=True)  # unit used even if the call fails
        try:
            answer = self.provider(question)
        except Exception:
            self._record("confirm", "EXTERNAL_PROVIDER_FAILURE", question)
            _fail("EXTERNAL_PROVIDER_FAILURE")
        return LABEL + answer, None
