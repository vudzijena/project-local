"""Open-local lane: general questions answered by the pinned local Qwen model, clearly marked UNCHECKED.

Reuses the existing reviewed Ollama transport (ollama.exchange: loopback only, allowlisted route, deadlines).
Rules:
- Runs only under a standing allowance the owner grants by command (calls per hour / per day, expiry).
  The chat can never grant or widen it.
- One model call per request; only the last user message is sent (no history, no documents, no reuse).
- Every answer is labelled UNCHECKED LOCAL ANSWER. The model is told to reply "I don't know" when unsure.
- The call log stores time, request SHA-256, byte length, seconds and outcome; never the text.
- Synthetic / non-confidential use only: no privacy-isolation claim.
"""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from .app import Blocked
from . import ollama

MODEL = ollama.QWEN25_MODEL
INPUT_LIMIT = 4000          # UTF-8 bytes of the user's question
TIMEOUT = 180               # seconds for one local generation (CPU)
LABEL = "UNCHECKED LOCAL ANSWER (local Qwen 2.5 3B; not verified, may be wrong):\n\n"
UNKNOWN = "I don't know"
SYSTEM = ("You are a careful local assistant. Answer briefly and plainly. "
          "You cannot browse the internet and you do not know today's news. "
          "If you are not sure of the answer, reply exactly: I don't know.")


def _fail(code):
    raise Blocked(code, code=code)


class OpenLocalLane:
    def __init__(self, state, *, exchange=ollama.exchange, clock=None):
        self.state = Path(state)
        self.exchange = exchange
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    @property
    def allowance_path(self):
        return self.state / "open-local-allowance.json"

    @property
    def log_path(self):
        return self.state / "open-local-calls.jsonl"

    def grant(self, per_hour, per_day, expires):
        """Owner command only. Replaces any earlier allowance."""
        per_hour, per_day = int(per_hour), int(per_day)
        expiry = datetime.fromisoformat(expires)
        if not (0 <= per_hour <= 120 and 0 <= per_day <= 1000 and per_hour <= max(per_day, 0)):
            _fail("OPEN_LOCAL_ALLOWANCE_INVALID")
        if expiry.tzinfo is None or expiry <= self.clock():
            _fail("OPEN_LOCAL_ALLOWANCE_INVALID")
        value = {"per_hour": per_hour, "per_day": per_day, "expires": expiry.isoformat()}
        self.state.mkdir(parents=True, exist_ok=True)
        self.allowance_path.write_text(json.dumps(value, sort_keys=True), encoding="utf8")
        return value

    def calls(self):
        if not self.log_path.exists():
            return []
        return [json.loads(line) for line in self.log_path.read_text(encoding="utf8").splitlines() if line]

    def _admit(self):
        if not self.allowance_path.exists():
            _fail("OPEN_LOCAL_ALLOWANCE_REQUIRED")
        allowance = json.loads(self.allowance_path.read_text(encoding="utf8"))
        now = self.clock()
        if datetime.fromisoformat(allowance["expires"]) <= now:
            _fail("OPEN_LOCAL_ALLOWANCE_EXPIRED")
        stamp = now.timestamp()
        made = [c["time"] for c in self.calls() if c.get("dispatched")]
        if sum(1 for t in made if stamp - t < 3600) >= allowance["per_hour"]:
            _fail("OPEN_LOCAL_HOURLY_LIMIT")
        if sum(1 for t in made if stamp - t < 86400) >= allowance["per_day"]:
            _fail("OPEN_LOCAL_DAILY_LIMIT")

    def _record(self, data, dispatched, outcome, seconds):
        entry = {"time": self.clock().timestamp(), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                 "dispatched": dispatched, "outcome": outcome, "seconds": round(seconds, 1)}
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.log_path, "a", encoding="utf8") as log:
            log.write(json.dumps(entry, sort_keys=True) + "\n")

    def answer(self, text):
        data = text.encode("utf8")
        if not 0 < len(data) <= INPUT_LIMIT:
            self._record(data, False, "OPEN_LOCAL_INPUT_LIMIT", 0)
            _fail("OPEN_LOCAL_INPUT_LIMIT")
        try:
            self._admit()
        except Blocked as error:
            self._record(data, False, error.code, 0)
            raise
        payload = {"model": MODEL, "system": SYSTEM, "prompt": text, "stream": False,
                   "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 512}}
        started = time.monotonic()
        try:
            body, _timing = self.exchange("POST", "/api/generate", payload, timeout=TIMEOUT)
            if body.get("model") not in (None, MODEL) or not isinstance(body.get("response"), str):
                raise ValueError("unexpected reply")
            answer = body["response"].strip()
            if not answer:
                raise ValueError("empty")
        except Exception:
            self._record(data, True, "OPEN_LOCAL_MODEL_FAILURE", time.monotonic() - started)
            _fail("OPEN_LOCAL_MODEL_FAILURE")
        unknown = UNKNOWN.lower() in answer.lower()
        self._record(data, True, "unknown" if unknown else "answered", time.monotonic() - started)
        if unknown:
            answer += ("\n\n(Skarva: the local model is not sure. Checked or external answers are not enabled yet.)")
        return LABEL + answer
