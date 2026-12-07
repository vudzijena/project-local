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
4. Escalation offer (Item 7, 27 Nov): when the open-local answer says "I don't know", the ROUTER calls
   offer(). Same order: marker in all messages and context first, then cap, then allowance; only then a
   one-time code (kind "offer") is issued, bound to SHA-256 of the original question alone. The offer
   shows the allowance left. "yes <code>" (or "confirm <code>") as the LAST user message sends ONLY that
   question: the most recent earlier user message that is not itself a yes/confirm reply must hash to
   the bound value. Earlier turns, documents and the workspace prompt are never sent. A low-confidence
   local answer only triggers the OFFER; the owner's code, the marker check and the allowance admit.
- The allowance comes only from the owner command (grant); the chat cannot grant or widen it.
- Logs store reason codes, SHA-256 and byte lengths only, never text.
5. Routing policy (1 Dec, routing_policy.py): when the owner's file says "external" for a task, the router calls
   send_direct(): same order (marker in all messages and context first, then cap, then allowance), then ONE call
   with ONLY the typed request text. No code. Offers record the task they were made for (code_task), so the router
   can refuse a "yes <code>" if the owner has since set that task to local_only.
6. Real provider (4 Dec, David; openai_provider.py, SKARVA_EXTERNAL=openai, Development/Testing only): the same lane and
   the same gates. send_direct refuses it (EXTERNAL_DIRECT_FAKE_ONLY), so every send needs the owner's code. The label,
   offer text and log name the provider. Each dispatched log entry records "provider" (fake|openai); after a real
   answer one extra entry (step "answer", not dispatched) records the answer's SHA-256 and byte length and the token
   counts from the API "usage" field. Never any text. Research offers and sends refuse a real provider
   (RESEARCH_EXTERNAL_FAKE_ONLY, owner decision 4 Dec). Answers are capped at 500 output tokens (owner decision 4 Dec,
   cost bound R11; openai_provider.MAX_OUTPUT_TOKENS).
7. AnythingLLM history (7 Dec, owner): AnythingLLM sends the whole chat, so the "yes <code>" request also carries this
   lane's own offer text, and the tripwire runs over it. The offer and ask texts therefore show NO hash: about 2% of
   12-hex prefixes look like a phone or health-card number and made the yes reply Confidential. The log keeps the hash.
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
CONFIRM = re.compile(r"(?:confirm|yes)\s+([A-Z0-9]{6})", re.IGNORECASE)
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

    kind = "fake"
    label = LABEL
    display = "FAKE in Development"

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

    def dispatched(self, provider=None):
        """Dispatched calls; provider "fake" or "openai" counts one kind (entries before 4 Dec have no field: fake)."""
        return sum(1 for c in self.calls() if c.get("dispatched")
                   and (provider is None or c.get("provider", "fake") == provider))

    provider_kind = property(lambda self: getattr(self.provider, "kind", None)
                             or ("fake" if getattr(self.provider, "simulated", False) is True else "real"))
    label = property(lambda self: getattr(self.provider, "label", LABEL))
    display = property(lambda self: getattr(self.provider, "display", "FAKE in Development"))

    def _send(self, step, text):
        """The ONE provider call of an admitted send. The unit is recorded as used before the call; no retry.
        A real provider's answer adds a not-dispatched "answer" entry: hash, length and token counts only."""
        self._record(step, "DISPATCH", text, dispatched=True)
        try:
            answer = self.provider(text)
        except Exception:
            self._record(step, "EXTERNAL_PROVIDER_FAILURE", text)
            _fail("EXTERNAL_PROVIDER_FAILURE")
        if self.provider_kind != "fake":
            usage = getattr(self.provider, "last_usage", None) or {}
            self._record(step, "ANSWERED", answer, model=getattr(self.provider, "model", None),
                         tokens={k: v for k, v in usage.items() if isinstance(v, int)})
        return answer

    def _write(self, path, value):
        self.state.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True), encoding="utf8")

    def has_code(self, code):
        """True if this code was ever issued (used or not), so a resend still reaches the lane and is refused."""
        return code.upper() in self._pending()

    def _pending(self):
        return json.loads(self.pending_path.read_text(encoding="utf8")) if self.pending_path.exists() else {}

    def _record(self, step, outcome, text="", dispatched=False, **numbers):
        data = text.encode("utf8")
        entry = dict(numbers, time=self.clock().timestamp(), step=step, outcome=outcome, dispatched=dispatched,
                     sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
        if dispatched:
            entry["provider"] = self.provider_kind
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
        code = self._issue(question, size, "prefix")
        self._record("ask", "CONFIRMATION_REQUESTED", question)
        return ("ASK BEFORE SEND. Nothing has been sent.\n"
                "Would send %d bytes to the EXTERNAL provider (%s).\n"
                "Allowance left: %d this hour, %d today.\n"
                "To send it once, reply with exactly: confirm %s  (valid 10 minutes, single use)."
                % (size, self.display, hour, day, code)), code

    def _issue(self, question, size, kind, **extra):
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        expires = self.clock() + CODE_LIFETIME
        pending = {k: v for k, v in self._pending().items()
                   if datetime.fromisoformat(v["expires"]) > self.clock() - timedelta(days=1)}
        pending[code] = dict(extra, request_sha256=_sha(question), bytes=size, expires=expires.isoformat(),
                             used=False, kind=kind)
        self._write(self.pending_path, pending)
        return code

    def code_task(self, code):
        """Task an issued code was made for (routing policy), or None if never issued. Older codes: general_question."""
        entry = self._pending().get(code.upper())
        if entry is None:
            return None
        return entry.get("task") or ("research" if entry.get("kind") == "research" else "general_question")

    def code_kind(self, code):
        """Kind of an issued code ("prefix", "offer" or "research"), or None if never issued."""
        entry = self._pending().get(code.upper())
        return entry.get("kind", "prefix") if entry else None

    # ---- research lane (30 Nov): the research lane builds the outgoing text; this lane admits and sends it ----
    def research_offer(self, query, **extra):
        """Issue a one-time code bound to SHA-256 of the exact outgoing research text. No call.
        The caller has already checked the marker over the whole conversation; it is checked again here."""
        if self.provider_kind != "fake":                                # 4 Dec owner decision: research is fake-only
            self._refuse("research-offer", "RESEARCH_EXTERNAL_FAKE_ONLY", query)
        if MARKER in query.lower():
            self._refuse("research-offer", "EXTERNAL_CONFIDENTIAL", query)
        size = len(query.encode("utf8"))
        if not query.strip():
            self._refuse("research-offer", "EXTERNAL_EMPTY_QUESTION")
        if size > ATTEMPT_CAP:
            self._refuse("research-offer", "EXTERNAL_ATTEMPT_CAP", query)
        try:
            hour, day = self._allowance_left()
        except Blocked as error:
            self._refuse("research-offer", error.code, query)
        code = self._issue(query, size, "research", **extra)
        self._record("research-offer", "OFFER_MADE", query)
        return code, hour, day

    def research_entry(self, code):
        entry = self._pending().get(code.upper())
        if entry is None or entry.get("kind") != "research":
            self._refuse("research-confirm", "EXTERNAL_CODE_INVALID")
        return entry

    def research_send(self, code, query):
        """Send the rebuilt research text once: same single-use, expiry, hash and allowance rules as _confirm."""
        if self.provider_kind != "fake":                                # 4 Dec owner decision: research is fake-only
            self._refuse("research-confirm", "RESEARCH_EXTERNAL_FAKE_ONLY", query)
        code = code.upper()
        pending = self._pending()
        entry = pending.get(code)
        if entry is None or entry.get("kind") != "research":
            self._refuse("research-confirm", "EXTERNAL_CODE_INVALID")
        if entry["used"]:
            self._refuse("research-confirm", "EXTERNAL_CODE_USED")
        if datetime.fromisoformat(entry["expires"]) <= self.clock():
            self._refuse("research-confirm", "EXTERNAL_CODE_EXPIRED")
        if _sha(query) != entry["request_sha256"]:
            self._refuse("research-confirm", "EXTERNAL_CODE_REQUEST_MISMATCH")
        if MARKER in query.lower():
            self._refuse("research-confirm", "EXTERNAL_CONFIDENTIAL", query)
        try:
            self._allowance_left()
        except Blocked as error:
            self._refuse("research-confirm", error.code, query)
        entry["used"] = True                                            # single use, before the call
        self._write(self.pending_path, pending)
        return self._send("research-confirm", query)

    def offer(self, messages, question, context="", task="general_question"):
        """Escalation offer, called by the router only after an "I don't know" local answer. No call."""
        question = question.strip()
        if contains_marker(messages, context):                       # 1. before anything else
            self._refuse("offer", "EXTERNAL_CONFIDENTIAL", question)
        if not question:
            self._refuse("offer", "EXTERNAL_EMPTY_QUESTION")
        size = len(question.encode("utf8"))
        if size > ATTEMPT_CAP:
            self._refuse("offer", "EXTERNAL_ATTEMPT_CAP", question)
        try:
            hour, day = self._allowance_left()
        except Blocked as error:
            self._refuse("offer", error.code, question)
        code = self._issue(question, size, "offer", task=task)
        self._record("offer", "OFFER_MADE", question)
        return ("Skarva can ask the EXTERNAL provider instead (%s). Nothing has been sent.\n"
                "Marker check passed (fixture rule only, not a privacy guarantee).\n"
                "Would send ONLY your question: %d bytes. Not sent: earlier messages, documents, "
                "workspace prompt.\n"
                "Allowance left: %d this hour, %d today.\n"
                "To send it once (valid 10 minutes, single use), reply with exactly this line:\n"
                "\n"
                "yes %s\n"
                "\n"
                "Any other reply sends nothing."
                % (self.display, size, hour, day, code)), code

    def send_direct(self, messages, question, context="", task="general_question"):
        """Routing policy "external" (1 Dec): send ONLY the typed request text once, no code. Same admission order
        as every other path: marker in all messages and context, cap, allowance. Unit used before the call."""
        question = question.strip()
        if getattr(self.provider, "simulated", False) is not True:   # 2 Dec: a real provider always needs a code
            self._refuse("direct", "EXTERNAL_DIRECT_FAKE_ONLY", question)
        if contains_marker(messages, context):                       # 1. before anything else
            self._refuse("direct", "EXTERNAL_CONFIDENTIAL", question)
        if not question:
            self._refuse("direct", "EXTERNAL_EMPTY_QUESTION")
        if len(question.encode("utf8")) > ATTEMPT_CAP:
            self._refuse("direct", "EXTERNAL_ATTEMPT_CAP", question)
        try:
            self._allowance_left()
        except Blocked as error:
            self._refuse("direct", error.code, question)
        return self.label + self._send("direct-" + task, question)

    @staticmethod
    def _original_question(messages, kind):
        users = [m["content"] for m in messages[:-1] if isinstance(m, dict) and m.get("role") == "user"
                 and isinstance(m.get("content"), str)]
        if kind == "offer":
            earlier = [t for t in users if not CONFIRM.fullmatch(t.strip())]
            return earlier[-1].strip() if earlier else None
        earlier = [t for t in users if t.strip().lower().startswith(PREFIX)]
        return question_of(earlier[-1]) if earlier else None

    def _confirm(self, code, messages):
        pending = self._pending()
        entry = pending.get(code)
        if not pending or entry is None:
            self._refuse("confirm", "EXTERNAL_NO_PENDING_REQUEST" if not pending else "EXTERNAL_CODE_INVALID")
        if entry["used"]:
            self._refuse("confirm", "EXTERNAL_CODE_USED")
        if datetime.fromisoformat(entry["expires"]) <= self.clock():
            self._refuse("confirm", "EXTERNAL_CODE_EXPIRED")
        question = self._original_question(messages, entry.get("kind", "prefix"))
        if question is None or _sha(question) != entry["request_sha256"]:
            self._refuse("confirm", "EXTERNAL_CODE_REQUEST_MISMATCH")
        try:
            self._allowance_left()
        except Blocked as error:
            self._refuse("confirm", error.code, question)
        entry["used"] = True                                           # single use, before the call
        self._write(self.pending_path, pending)
        return self.label + self._send("confirm", question), None       # unit used even if the call fails
