"""Confidentiality check (2 Dec 2026, owner; confidential-check-options recommendation D + B + A). Fixed code, no AI.

Data class of one request: "public" or "confidential". Public needs ALL of:
- D  model name skarva-public (skarva-v1 and anything else = confidential; unknown names are refused earlier anyway);
- B  no tripwire hit anywhere in the conversation (every message, every role) or in the system context:
     words confidential / private / patient / resident / "do not share"; a name from the fictional roster file
     fixtures/synthetic/roster.json; a phone number, email address, date of birth or health-card number pattern;
- A  (change 3) no pinned documents or attachments (system-message context).
The tripwire can only BLOCK (make a request confidential); nothing here can make a request public.
Any error (roster missing or broken, unexpected input, a bug) = confidential (change 5).
Only class and rule codes leave this module; never text, names or matched values.
Text is NFKC-normalised and case-folded before matching, so full-width or capital letters do not slip past.
"""
import json
import re
import unicodedata
from pathlib import Path

from .anythingllm_bridge import model_class

DEFAULT_ROSTER = Path(__file__).resolve().parents[2] / "fixtures" / "synthetic" / "roster.json"
ROSTER_LIMIT = 65536
WORDS = (
    ("word-confidential", re.compile(r"\bconfidential")),
    ("word-private", re.compile(r"\bprivate")),
    ("word-patient", re.compile(r"\bpatients?\b")),
    ("word-resident", re.compile(r"\bresidents?\b")),
    ("word-do-not-share", re.compile(r"\bdo\s+not\s+share\b")),
)
PATTERNS = (
    ("pattern-email", re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}")),
    ("pattern-phone", re.compile(r"(?<![0-9])(?:\+?1[\s.-]?)?\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}(?![0-9])")),
    ("pattern-health-card", re.compile(r"(?<![0-9])[0-9]{4}[\s-]?[0-9]{3}[\s-]?[0-9]{3}(?:[\s-]?[a-z]{2})?(?![0-9a-z])")),
    ("pattern-dob", re.compile(r"\b(?:dob|d\.o\.b|date\s+of\s+birth|birth\s*date|born\s+on)\b"
                               r"|(?<![0-9])(?:19|20)[0-9]{2}-[0-9]{1,2}-[0-9]{1,2}(?![0-9])"
                               r"|(?<![0-9])[0-9]{1,2}[/.][0-9]{1,2}[/.](?:19|20)?[0-9]{2}(?![0-9])")),
)


def _norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def load_roster(path=DEFAULT_ROSTER):
    """List of normalised names. Raises on a missing, oversized or malformed file (caller treats it as a block)."""
    data = Path(path).read_bytes()
    if len(data) > ROSTER_LIMIT:
        raise ValueError("ROSTER_SIZE")
    value = json.loads(data.decode("utf-8-sig"))
    names = value["names"] if isinstance(value, dict) else None
    if (not isinstance(names, list) or not names or len(names) > 500
            or any(not isinstance(n, str) or not 2 <= len(n.strip()) <= 80 for n in names)):
        raise ValueError("ROSTER_FORMAT")
    return [_norm(" ".join(n.split())) for n in names]


def tripwire(parts, roster):
    """Rule codes hit by any part (list of strings). Block only."""
    text = "\n".join(_norm(p) for p in parts if isinstance(p, str))
    spaced = " ".join(text.split())
    rules = [code for code, rx in WORDS + PATTERNS if rx.search(text)]
    if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", spaced) for name in roster):
        rules.append("roster-name")
    return rules


class Classifier:
    def __init__(self, roster_path=DEFAULT_ROSTER):
        self.roster_path = roster_path

    def classify(self, model, messages, context=""):
        """('public' | 'confidential', sorted rule codes). Never raises."""
        try:
            rules = [] if model_class(model) == "public" else ["model-confidential"]
            if not isinstance(messages, list):
                raise ValueError("MESSAGES")
            parts = [m.get("content") for m in messages if isinstance(m, dict)] + [context or ""]
            if any(not isinstance(p, str) for p in parts):
                rules.append("content-not-text")
                parts = [p for p in parts if isinstance(p, str)]
            # Change 3 (A): pinned documents / attachments arrive as system-message context. Any non-empty system
            # message (or context passed by the router) blocks; so does any non-text content.
            if ((context or "").strip() or any(isinstance(m, dict) and m.get("role") == "system"
                                               and str(m.get("content") or "").strip() for m in messages)):
                rules.append("attached-context")
            try:
                roster = load_roster(self.roster_path)
            except Exception:
                rules.append("roster-unavailable")
                roster = []
            rules += tripwire(parts, roster)
            rules = sorted(set(rules))
            return ("public" if not rules else "confidential"), rules
        except Exception:
            return "confidential", ["classifier-error"]
