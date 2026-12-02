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

Approved public prompt (2 Dec 2026, owner, A2 fix): AnythingLLM sends its workspace prompt as a system message. The
owner can approve ONE exact prompt text (approve-public-prompt <file>; its SHA-256 is stored in
state-local/public-prompt.json; revoke-public-prompt removes it). For model skarva-public ONLY, a system message whose
text equals the approved text (outer whitespace trimmed, line endings normalised to LF) is not attached-context.
Anything else in a system message still is. The tripwire still runs over the approved text. Missing or broken file =
no approved prompt.
"""
from datetime import datetime, timezone
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from .anythingllm_bridge import model_class

DEFAULT_ROSTER = Path(__file__).resolve().parents[2] / "fixtures" / "synthetic" / "roster.json"
ROSTER_LIMIT = 65536
PROMPT_FILE = "public-prompt.json"
PROMPT_LIMIT = 8192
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


def normalise_prompt(text):
    """Exact-match form of a prompt: CRLF/CR -> LF, outer whitespace trimmed. Nothing else changes."""
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def prompt_hash(text):
    data = normalise_prompt(text).encode("utf8")
    return hashlib.sha256(data).hexdigest(), len(data)


def load_approved_prompt(state):
    """Approved SHA-256 (64 hex) or None. Missing, unreadable or broken file -> None (stays confidential)."""
    try:
        if state is None:
            return None
        value = json.loads((Path(state) / PROMPT_FILE).read_bytes().decode("utf-8-sig"))
        digest = value.get("sha256") if isinstance(value, dict) else None
        if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest):
            return digest
    except Exception:
        pass
    return None


def approve_public_prompt(state, path):
    """Owner command (caller checks permission first). Stores only the hash and length, never the text."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return {"status": "refused", "reason": "PUBLIC_PROMPT_FILE_MISSING", "changed": False}
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError:
        return {"status": "refused", "reason": "PUBLIC_PROMPT_NOT_UTF8", "changed": False}
    if not normalise_prompt(text):
        return {"status": "refused", "reason": "PUBLIC_PROMPT_EMPTY", "changed": False}
    digest, size = prompt_hash(text)
    if size > PROMPT_LIMIT:
        return {"status": "refused", "reason": "PUBLIC_PROMPT_TOO_LONG", "changed": False}
    try:
        warnings = tripwire([text], load_roster())
    except Exception:
        warnings = ["roster-unavailable"]
    value = {"sha256": digest, "bytes": size, "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    Path(state).mkdir(parents=True, exist_ok=True)
    tmp = Path(state) / (PROMPT_FILE + ".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True), encoding="utf8")
    tmp.replace(Path(state) / PROMPT_FILE)
    result = dict(value, status="approved", changed=True,
                  note="Only skarva-public. The tripwire still runs over this text.")
    if warnings:
        result["tripwire_warning"] = warnings      # approved, but requests carrying it will stay confidential
    return result


def revoke_public_prompt(state):
    path = Path(state) / PROMPT_FILE
    if not path.exists():
        return {"status": "none", "changed": False}
    path.unlink()
    return {"status": "revoked", "changed": True}


def system_hashes(messages):
    """[{sha256, bytes}] of every system message (normalised form, as compared with the approved hash). No text."""
    out = []
    for m in messages if isinstance(messages, list) else []:
        if isinstance(m, dict) and m.get("role") == "system" and isinstance(m.get("content"), str):
            digest, size = prompt_hash(m["content"])
            out.append({"sha256": digest, "bytes": size})
    return out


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
    def __init__(self, roster_path=DEFAULT_ROSTER, state=None):
        self.roster_path = roster_path
        self.state = state            # folder holding public-prompt.json (runner: state-local); None = no approval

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
            approved = load_approved_prompt(self.state) if model_class(model) == "public" else None
            systems = [m.get("content") for m in messages if isinstance(m, dict) and m.get("role") == "system"]
            texts = [s for s in systems if isinstance(s, str) and s.strip()]
            if any(prompt_hash(s)[0] != approved for s in texts):       # approved is None -> every one counts
                rules.append("attached-context")
            if (context or "").strip() and context != "\n\n".join(s for s in systems if isinstance(s, str)):
                rules.append("attached-context")                         # context from anywhere else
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
