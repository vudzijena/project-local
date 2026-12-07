"""Research reuse (option 2, owner decisions of 30 Nov 2026). Development first.

Store (step 1):
- A SEPARATE SQLite file, research.sqlite3, in the runner's state folder. The meeting coordinator database
  (coordinator.sqlite3) is never opened or changed by this module.
- One row per research record. States: draft, approved, revoked, superseded. Every change is written to
  the `events` table (ids, states, hashes and dates only; never topic, findings or question text).
- Record id = UUID5 of (topic key, scope, policy version, artifact SHA-256), so the same content for the
  same topic always gets the same id (registering the same file twice adds no row).
- Topic key (design "How a user asks", owner decision 4 / expected-outcomes R9): lowercase, runs of
  whitespace collapsed to one space, outer spaces trimmed, ONE trailing full stop removed. Match is exact;
  there is no fuzzy or similar-topic match.
- Reading never creates the file and never writes (a reuse adds no row and no event).
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import uuid

from .app import Blocked

FILE_NAME = "research.sqlite3"
POLICY_VERSION = "research-v1"
SCOPE = "alice-only"
STATUSES = ("draft", "approved", "revoked", "superseded")
TOPIC_LIMIT = 120


def fail(code):
    raise Blocked(code, code=code)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def sha(text):
    return hashlib.sha256(text.encode("utf8") if isinstance(text, str) else text).hexdigest()


def topic_key(text):
    """Exact topic key. Pure, no I/O. Raises RESEARCH_TOPIC_INVALID."""
    if not isinstance(text, str):
        fail("RESEARCH_TOPIC_INVALID")
    key = " ".join(text.split()).lower()
    if key.endswith("."):
        key = key[:-1].rstrip()
    if not 1 <= len(key) <= TOPIC_LIMIT or any(ord(c) < 32 or ord(c) == 127 for c in key):
        fail("RESEARCH_TOPIC_INVALID")
    return key


def record_id(key, artifact_sha):
    binding = canonical({"topic_key": key, "scope": SCOPE, "policy_version": POLICY_VERSION, "artifact_sha256": artifact_sha})
    return str(uuid.uuid5(uuid.NAMESPACE_URL, binding))


SCHEMA = """
BEGIN IMMEDIATE;
CREATE TABLE records(id TEXT PRIMARY KEY, topic_key TEXT NOT NULL, scope TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('draft','approved','revoked','superseded')),
  content TEXT NOT NULL, artifact_sha TEXT NOT NULL, file_sha TEXT, review_by TEXT, approval TEXT,
  previous_id TEXT, lane TEXT NOT NULL, policy_version TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE events(seq INTEGER PRIMARY KEY, time TEXT NOT NULL, kind TEXT NOT NULL, record_id TEXT, detail TEXT NOT NULL);
PRAGMA user_version=1;
COMMIT;
"""


class ResearchStore:
    """research.sqlite3 in `root`. Constructor does no I/O."""

    def __init__(self, root, *, clock=None):
        self.root = Path(root).absolute()
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    path = property(lambda self: self.root / FILE_NAME)

    @contextmanager
    def database(self, *, write=False):
        path = self.path
        if path.name != FILE_NAME or path.parent != self.root:
            fail("RESEARCH_STATE_REDIRECTED")
        fresh = False
        if not path.exists():
            if not write:
                yield None      # nothing stored yet: reading never creates the file
                return
            self.root.mkdir(parents=True, exist_ok=True)
            fresh = True
        db = None
        try:
            db = sqlite3.connect(path.as_uri() + ("?mode=rwc" if write else "?mode=ro"), uri=True, timeout=5,
                                 isolation_level=None)
            db.row_factory = sqlite3.Row
            if fresh:
                db.executescript(SCHEMA)
            if db.execute("PRAGMA user_version").fetchone()[0] != 1:
                fail("RESEARCH_STATE_SCHEMA_MISMATCH")
            yield db
        except sqlite3.OperationalError as error:
            fail("RESEARCH_WRITER_BUSY" if "locked" in str(error).lower() else "RESEARCH_STATE_IO_FAILED")
        except sqlite3.DatabaseError:
            fail("RESEARCH_STATE_CORRUPT")
        finally:
            if db is not None:
                db.close()

    @contextmanager
    def transaction(self, db):
        db.execute("BEGIN IMMEDIATE")
        try:
            yield
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise

    def event(self, db, kind, record_id=None, **detail):
        db.execute("INSERT INTO events(time,kind,record_id,detail) VALUES(?,?,?,?)",
                   (self.clock().isoformat(), kind, record_id, canonical(detail)))

    @staticmethod
    def _record(row):
        if row is None:
            return None
        value = dict(row)
        value["content"] = json.loads(value["content"])
        value["approval"] = json.loads(value["approval"]) if value["approval"] else None
        return value

    # ---- reads (no writes, no file creation) ----
    def get(self, rid):
        with self.database() as db:
            return None if db is None else self._record(db.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone())

    def records(self):
        with self.database() as db:
            return [] if db is None else [self._record(r) for r in db.execute("SELECT * FROM records ORDER BY created, id")]

    def events(self):
        with self.database() as db:
            return [] if db is None else [dict(r, detail=json.loads(r["detail"])) for r in db.execute("SELECT * FROM events ORDER BY seq")]

    def for_topic(self, key):
        """All records for the exact topic key, newest first."""
        with self.database() as db:
            if db is None:
                return []
            return [self._record(r) for r in db.execute("SELECT * FROM records WHERE topic_key=? ORDER BY created DESC, id", (key,))]

    def approved(self, key):
        return next((r for r in self.for_topic(key) if r["status"] == "approved"), None)

    # ---- writes ----
    def save_draft(self, content, *, lane, file_sha=None, previous_id=None):
        """Store content as a DRAFT. Same topic + same content -> same id, no new row. Returns (record, created)."""
        key = topic_key(content.get("topic_key", ""))
        if content["topic_key"] != key:
            fail("RESEARCH_TOPIC_INVALID")
        artifact = canonical(content)
        artifact_sha = sha(artifact)
        rid = record_id(key, artifact_sha)
        with self.database(write=True) as db, self.transaction(db):
            existing = db.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone()
            if existing is not None:
                return self._record(existing), False
            if previous_id is not None:
                base = db.execute("SELECT status, topic_key FROM records WHERE id=?", (previous_id,)).fetchone()
                if base is None or base["topic_key"] != key or base["status"] in ("revoked", "superseded"):
                    fail("RESEARCH_PREVIOUS_RECORD_NOT_USABLE")   # a revoked record is never a base
            db.execute("INSERT INTO records(id,topic_key,scope,status,content,artifact_sha,file_sha,review_by,approval,"
                       "previous_id,lane,policy_version,created) VALUES(?,?,?,'draft',?,?,?,NULL,NULL,?,?,?,?)",
                       (rid, key, SCOPE, artifact, artifact_sha, file_sha, previous_id, lane, POLICY_VERSION,
                        self.clock().isoformat()))
            self.event(db, "research_draft_saved", rid, artifact_sha256=artifact_sha, file_sha256=file_sha,
                       previous_id=previous_id, lane=lane, status="draft")
        return self.get(rid), True

    def transition(self, rid, allowed, to, *, refusal, approval=None, review_by=None, kind=None, **detail):
        """Move a record from one of `allowed` states to `to` and record the event. Returns the record."""
        with self.database(write=True) as db, self.transaction(db):
            row = db.execute("SELECT * FROM records WHERE id=?", (rid,)).fetchone()
            if row is None:
                fail("RESEARCH_RECORD_NOT_FOUND")
            if row["status"] not in allowed:
                fail(refusal)
            if to == "approved":
                db.execute("UPDATE records SET status='approved', approval=?, review_by=? WHERE id=?",
                           (canonical(approval), review_by, rid))
                # At most one approved record per topic: an approved update marks the old one superseded.
                for old in db.execute("SELECT id FROM records WHERE topic_key=? AND status='approved' AND id<>?",
                                      (row["topic_key"], rid)).fetchall():
                    db.execute("UPDATE records SET status='superseded' WHERE id=?", (old["id"],))
                    self.event(db, "research_superseded", old["id"], by=rid, previous_status="approved", status="superseded")
            else:
                db.execute("UPDATE records SET status=? WHERE id=?", (to, rid))
            self.event(db, kind or "research_" + to, rid, previous_status=row["status"], status=to, review_by=review_by, **detail)
        return self.get(rid)


# ---------------------------------------------------------------------------------------------------------
# Owner-only commands (step 2). Permission is checked FIRST: a non-owner gets DENIED before any file is opened
# or the research database is read. Refusals raise Blocked with a code (the runner prints it, no traceback).
#   register-research <file>                         reviewed fictional/public JSON report -> DRAFT
#   approve-research <id> <artifact_sha256> [review_by]   DRAFT -> approved (review_by default 90, max 180 days)
#   renew-research <id> [review_by]                  approved only, same bytes, same 90/180 limits (NOT the
#                                                    7-day meeting renewal cap)
#   revoke-research <id>                             -> revoked; never reused, renewed or used as a base again
#   review-research <id> / research-records          read only
# review_by is a number of days (1-180) or a date YYYY-MM-DD (UTC midnight, in the future, at most 180 days).
# ---------------------------------------------------------------------------------------------------------
FILE_LIMIT = 65536
MARKER = "confidential"            # same fixture marker as external.py; a file containing it is refused
CONFIRM_RESEARCH = "I reviewed and approve these exact bytes"   # same sentence as meeting results
DEFAULT_REVIEW_DAYS = 90
MAX_REVIEW_DAYS = 180
DATA_CLASSES = ("fictional", "public")
CONFIDENCE = ("low", "medium", "high")
REQUIRED = ("topic", "data_class", "researched_on", "search_from", "search_to", "sources", "findings", "limits", "confidence")
OPTIONAL = ("contradictions",)


class Refused(Blocked):
    """Blocked with a plain detail (for example which field is missing)."""
    def __init__(self, code, detail=""):
        super().__init__(detail or code, code=code)
        self.detail = detail


def owner(actor):
    from .meeting_coordinator import permission   # same single-owner rule as every other command
    permission(actor)


def _date(value, field):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field %s must be a date YYYY-MM-DD" % field)


def _text(value, field, limit=4000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 and c not in "\n\t" for c in value):
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field %s must be non-empty text" % field)
    return value.strip()


def read_report(path):
    """Read and check a report file. Returns (content, file_sha256). Pure apart from reading the one file."""
    from .meeting_coordinator import parse_json
    path = Path(path)
    if not path.is_file():
        raise Refused("RESEARCH_FILE_MISSING", "no file at the given path")
    data = path.read_bytes()
    if len(data) > FILE_LIMIT:
        raise Refused("RESEARCH_FILE_TOO_LARGE", "file is larger than %d bytes" % FILE_LIMIT)
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError:
        raise Refused("RESEARCH_FILE_NOT_JSON", "file is not UTF-8 text")
    if not text.strip():
        raise Refused("RESEARCH_FILE_EMPTY", "file is empty")
    if MARKER in text.lower():
        raise Refused("RESEARCH_FILE_CONFIDENTIAL", "file contains the confidential marker; not registered")
    try:
        report = parse_json(text)
    except Blocked:
        raise Refused("RESEARCH_FILE_NOT_JSON", "file is not a JSON object")
    if not isinstance(report, dict):
        raise Refused("RESEARCH_FILE_NOT_JSON", "file is not a JSON object")
    for field in REQUIRED:
        if field not in report:
            raise Refused("RESEARCH_FILE_INCOMPLETE", "missing field %s" % field)
    extra = sorted(set(report) - set(REQUIRED) - set(OPTIONAL))
    if extra:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "unknown field %s" % extra[0])
    if report["data_class"] not in DATA_CLASSES:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field data_class must be fictional or public")
    if report["confidence"] not in CONFIDENCE:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field confidence must be low, medium or high")
    key = topic_key(_text(report["topic"], "topic", TOPIC_LIMIT))
    dates = {f: _date(report[f], f) for f in ("researched_on", "search_from", "search_to")}
    if not dates["search_from"] <= dates["search_to"]:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field search_from must not be after search_to")
    if not isinstance(report["sources"], list) or not 1 <= len(report["sources"]) <= 20:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field sources must list 1 to 20 sources")
    sources = []
    for i, source in enumerate(report["sources"]):
        name = "sources[%d]" % i
        if not isinstance(source, dict) or set(source) - {"title", "url", "source_date", "accessed", "passage"}:
            raise Refused("RESEARCH_FILE_INCOMPLETE", "field %s has unknown or missing parts" % name)
        if not (source.get("title") or source.get("url")):
            raise Refused("RESEARCH_FILE_INCOMPLETE", "field %s needs a title or url" % name)
        item = {k: _text(source[k], name + "." + k, 500) for k in ("title", "url") if k in source}
        item.update(source_date=_date(source.get("source_date"), name + ".source_date"),
                    accessed=_date(source.get("accessed"), name + ".accessed"),
                    passage=_text(source.get("passage"), name + ".passage"))
        item["passage_sha256"] = sha(item["passage"])
        sources.append(item)
    if not isinstance(report["findings"], list) or not 1 <= len(report["findings"]) <= 20:
        raise Refused("RESEARCH_FILE_INCOMPLETE", "field findings must list 1 to 20 findings")
    content = {"topic_key": key, "topic_text": " ".join(report["topic"].split()), "data_class": report["data_class"],
               "sources": sources, "findings": [_text(f, "findings[%d]" % i) for i, f in enumerate(report["findings"])],
               "contradictions": _text(report["contradictions"], "contradictions") if report.get("contradictions") else "",
               "limits": _text(report["limits"], "limits"), "confidence": report["confidence"], **dates}
    return content, sha(data)


def review_by_date(value, now):
    """Default 90 days; a number of days 1-180 or a date YYYY-MM-DD at most 180 days ahead. Returns ISO text."""
    from datetime import timedelta
    if value is None:
        return (now + timedelta(days=DEFAULT_REVIEW_DAYS)).isoformat()
    text = str(value).strip()
    try:
        if text.lstrip("-").isdigit():
            when = now + timedelta(days=int(text))
        else:
            if len(text) != 10:
                raise ValueError
            when = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except (ValueError, OverflowError):
        raise Refused("RESEARCH_REVIEW_BY_INVALID", "review_by must be a number of days or a date YYYY-MM-DD")
    if when <= now:
        raise Refused("RESEARCH_REVIEW_BY_NOT_IN_FUTURE", "review_by must be in the future")
    if when > now + timedelta(days=MAX_REVIEW_DAYS):
        raise Refused("RESEARCH_REVIEW_BY_EXCEEDS_180_DAYS", "review_by must be at most 180 days ahead")
    return when.isoformat()


def _rid(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value:
            raise ValueError
    except ValueError:
        raise Refused("RESEARCH_RECORD_ID_INVALID", "record id must be the id printed by register-research")
    return value


def _found(store, rid):
    record = store.get(rid)
    if record is None:
        raise Refused("RESEARCH_RECORD_NOT_FOUND", "no research record with this id")
    return record


def _summary(record, **extra):
    return dict({"id": record["id"], "status": record["status"], "topic_key": record["topic_key"],
                 "artifact_sha256": record["artifact_sha"], "review_by": record["review_by"],
                 "previous_id": record["previous_id"], "model_calls": 0}, **extra)


def register_research(store, actor, path):
    owner(actor)                                  # before the file is opened
    content, file_sha = read_report(path)
    base = store.approved(content["topic_key"])   # an approved (fresh or stale) record is the one it replaces
    record, created = store.save_draft(content, lane="registered-file", file_sha=file_sha,
                                       previous_id=base["id"] if base else None)
    return _summary(record, file_sha256=file_sha, already_registered=not created,
                    next="approve-research %s %s [days or YYYY-MM-DD]" % (record["id"], record["artifact_sha"]))


def approve_research(store, actor, rid, artifact_sha, review_by=None):
    owner(actor)
    rid = _rid(rid)
    when = review_by_date(review_by, store.clock())          # refused before anything changes
    record = _found(store, rid)
    if record["status"] != "draft":
        raise Refused("RESEARCH_DRAFT_REQUIRED", "only a draft can be approved (use renew-research for approved records)")
    if artifact_sha != record["artifact_sha"] or sha(canonical(record["content"])) != record["artifact_sha"]:
        raise Refused("RESEARCH_REVIEWED_BYTES_CHANGED", "artifact_sha256 does not match the stored draft")
    approval = {"approver": actor, "approved_at": store.clock().isoformat(), "artifact_sha256": artifact_sha,
                "review_by": when, "confirmation": CONFIRM_RESEARCH, "policy_version": POLICY_VERSION}
    record = store.transition(rid, ("draft",), "approved", refusal="RESEARCH_DRAFT_REQUIRED", approval=approval,
                              review_by=when, artifact_sha256=artifact_sha)
    return _summary(record)


def renew_research(store, actor, rid, review_by=None):
    owner(actor)
    rid = _rid(rid)
    when = review_by_date(review_by, store.clock())
    record = _found(store, rid)
    if record["status"] != "approved":
        raise Refused("ONLY_APPROVED_RESEARCH_IS_RENEWED", "record is %s; only approved records are renewed" % record["status"])
    if sha(canonical(record["content"])) != record["approval"]["artifact_sha256"]:
        raise Refused("RESEARCH_REVIEWED_BYTES_CHANGED", "stored bytes differ from the approved bytes")
    approval = dict(record["approval"], review_by=when, renewed_at=store.clock().isoformat())
    record = store.transition(rid, ("approved",), "approved", refusal="ONLY_APPROVED_RESEARCH_IS_RENEWED",
                              approval=approval, review_by=when, kind="research_renewed")
    return _summary(record)


def revoke_research(store, actor, rid):
    owner(actor)
    rid = _rid(rid)
    record = _found(store, rid)
    if record["status"] == "revoked":
        return _summary(record, already_revoked=True)
    return _summary(store.transition(rid, ("draft", "approved", "superseded"), "revoked", refusal="RESEARCH_RECORD_NOT_FOUND"))


def review_research(store, actor, rid):
    owner(actor)
    record = _found(store, _rid(rid))
    return dict(_summary(record), content=record["content"], approval=record["approval"], lane=record["lane"],
                file_sha256=record["file_sha"])


def research_records(store, actor):
    owner(actor)
    return [_summary(r) for r in store.records()]


SEED_BACKDATE_DAYS = 100     # beta approved "100 days ago" with review_by 90 days -> stale by 10 days


def seed_fixtures(store, actor, folder):
    """Step 5, Development/Testing only (the runner refuses it elsewhere). Loads the fictional fixtures into an
    EMPTY research.sqlite3: alpha approved, beta approved but stale (approved with a clock 100 days back,
    recorded as an event), gamma approved then revoked, epsilon draft, cognitive decline screening approved."""
    from datetime import timedelta
    owner(actor)
    if store.records():
        raise Refused("RESEARCH_SEED_STATE_NOT_EMPTY", "research.sqlite3 already has records; seed only fresh state")
    folder = Path(folder)
    out = {}

    def approve(st, rec):
        return approve_research(st, actor, rec["id"], rec["artifact_sha256"])

    for name, plan in (("alpha.json", "approve"), ("beta.json", "stale"), ("gamma.json", "revoke"),
                       ("epsilon.json", "draft"), ("cognitive-decline-screening.json", "approve")):
        rec = register_research(store, actor, folder / name)
        if plan in ("approve", "revoke"):
            rec = approve(store, rec)
        if plan == "revoke":
            rec = revoke_research(store, actor, rec["id"])
        if plan == "stale":
            past = store.clock() - timedelta(days=SEED_BACKDATE_DAYS)
            rec = approve(ResearchStore(store.root, clock=lambda: past), rec)
            with store.database(write=True) as db, store.transaction(db):
                store.event(db, "research_fixture_backdated", rec["id"], approved_at=past.isoformat(),
                            review_by=rec["review_by"], note="fixture only")
        out[rec["topic_key"]] = {"id": rec["id"], "status": rec["status"], "review_by": rec["review_by"]}
    return out


# ---------------------------------------------------------------------------------------------------------
# Research lane (step 4). Called by the router only after permission and the model-name check.
# - Reusable (approved, today before review_by, same policy, bytes match the approval): findings, sources and
#   limits + "Reused record <id>, researched <date>, review by <date>. No AI call." Allowed even when the
#   confidential marker is in the conversation (local reuse sends nothing).
# - Stale (approved, today on/after review_by): never shown. Update offer; only the topic and the search cutoff
#   would leave: "What changed on <topic> since <cutoff>?".
# - None, revoked, superseded-only or draft-only: "No reusable research on <topic>." + new-research offer;
#   only the topic would leave. Revoked or draft text is never shown and never used as a base.
# - Before any offer: the confidential marker over the whole conversation and context -> no code, nothing sent.
# - External lane off (Production): "Research lane not enabled. Nothing sent."
# - "yes <code>": exactly one (fake) provider call; the answer is saved as a DRAFT (an update keeps previous_id;
#   approving it later marks the old record superseded). A draft is never reused before owner approval.
# ---------------------------------------------------------------------------------------------------------
NOT_ENABLED = "Research lane not enabled. Nothing sent."
# 4 Dec 2026 (owner decision): research offers stay FAKE-only. With a real provider (SKARVA_EXTERNAL=openai) the
# research lane makes no offer and sends nothing: gpt-4o-mini has no web search, so it cannot produce sourced
# research records. Approved reuse is unchanged. Revisit with David's "store external answers" idea.
FAKE_ONLY = "Research offers use only the FAKE provider for now; the real external provider is not used for research. Nothing sent."
DRAFT_LIMITS = "Unchecked answer from the FAKE external provider (Development). Owner review required before reuse."


def _day(value):
    return value[:10] if value else "?"


def _contains_marker(messages, context=""):
    parts = [m.get("content") for m in messages if isinstance(m, dict)] + [context]
    return any(isinstance(p, str) and MARKER in p.lower() for p in parts)


def new_query(key):
    return "Research this topic: %s" % key


def update_query(key, cutoff):
    return "What changed on %s since %s?" % (key, cutoff)


class ResearchLane:
    def __init__(self, store, *, external_lane=None):
        self.store = store
        self.external = external_lane      # None = external lane off (Production)

    def _real_provider(self):
        """True when the external lane's provider is real (not the in-process fake): research is then not offered."""
        return self.external is not None and getattr(self.external.provider, "simulated", False) is not True

    def reusable(self, record):
        if record is None or record["status"] != "approved" or record["policy_version"] != POLICY_VERSION:
            return False
        approval = record["approval"] or {}
        if approval.get("artifact_sha256") != record["artifact_sha"] or sha(canonical(record["content"])) != record["artifact_sha"]:
            return False
        return self.store.clock() < datetime.fromisoformat(record["review_by"])

    @staticmethod
    def _reuse_text(record):
        c = record["content"]
        lines = ["Research on %s (approved record; %s data):" % (c.get("topic_text", c["topic_key"]), c.get("data_class", "?")),
                 "", "Findings:"] + ["- " + f for f in c["findings"]] + ["", "Sources:"]
        for s in c["sources"]:
            lines.append("- %s (source date %s, accessed %s)%s" % (s.get("title") or s.get("url"), s["source_date"],
                                                                 s["accessed"], " " + s["url"] if s.get("title") and s.get("url") else ""))
        if c.get("contradictions"):
            lines += ["", "Contradictions: " + c["contradictions"]]
        lines += ["", "Limits: " + c["limits"], "Confidence: " + c["confidence"], "",
                  "Reused record %s, researched %s, review by %s. No AI call." % (record["id"], c["researched_on"],
                                                                              _day(record["review_by"]))]
        return "\n".join(lines)

    def handle(self, key, messages, context="", setting="ask_first"):
        """Returns (reply text, state). Approved fresh records are reused first in every setting.
        Routing policy (1 Dec): local_only -> no offer, nothing sent; ask_first -> offer with a code (unchanged);
        external -> send the same fixed text once with no code and save a DRAFT (only then is the file written)."""
        record = self.store.approved(key)
        if self.reusable(record):
            return self._reuse_text(record), {"status": "reused", "record_id": record["id"], "ai_calls": 0,
                                              "authority": "Approved research record; no AI call."}
        stale = (record is not None and record["policy_version"] == POLICY_VERSION
                 and self.store.clock() >= datetime.fromisoformat(record["review_by"]))
        if stale:
            header = "Record %s passed its review date on %s. Not reused." % (record["id"], _day(record["review_by"]))
            outcome, cutoff = "stale", record["content"]["search_to"]
        else:
            header = "No reusable research on %s." % key
            outcome, cutoff = "none", None
        if _contains_marker(messages, context):                       # before any offer, allowance or code
            return (header + "\n\nBlocked: EXTERNAL_CONFIDENTIAL. No offer made; nothing sent.",
                    {"status": "blocked", "outcome": outcome, "reason": "EXTERNAL_CONFIDENTIAL"})
        if setting == "local_only":
            return (header + "\n\nNot offered: the routing policy for research is local_only. Nothing sent.",
                    {"status": "local_only", "outcome": outcome, "reason": "ROUTING_POLICY_LOCAL_ONLY"})
        if self.external is None:
            return header + "\n\n" + NOT_ENABLED, {"status": "not_enabled", "outcome": outcome,
                                                   "reason": "RESEARCH_LANE_NOT_ENABLED"}
        if self._real_provider():                                     # 4 Dec owner decision: fake-only
            return header + "\n\n" + FAKE_ONLY, {"status": "not_enabled", "outcome": outcome,
                                                 "reason": "RESEARCH_EXTERNAL_FAKE_ONLY"}
        query = update_query(key, cutoff) if stale else new_query(key)
        try:
            code, hour, day = self.external.research_offer(query, mode=outcome, topic_sha256=sha(key),
                                                           previous_id=record["id"] if stale else None)
        except Blocked as error:
            return (header + "\n\nBlocked: " + error.code + ". No offer made; nothing sent.",
                    {"status": "blocked", "outcome": outcome, "reason": error.code})
        if setting == "external" and getattr(self.external.provider, "simulated", False) is not True:
            setting = "ask_first"                                      # 2 Dec: a real provider always needs a code
        if setting == "external":                                      # owner policy: no code, one call
            text, state = self._send_and_save(code, key, query, record["id"] if stale else None, cutoff)
            return header + "\n\nSent once to the EXTERNAL provider (routing policy: external).\n\n" + text, state
        ask = ("To research only what changed on %s since %s, reply with exactly this line (valid 10 minutes, single use):"
               % (key, cutoff) if stale else
               "To ask for new research once, reply with exactly this line (valid 10 minutes, single use):")
        text = (header + "\n\n"
                "Skarva can ask the EXTERNAL provider (FAKE in Development). Nothing has been sent.\n"
                "Marker check passed (fixture rule only, not a privacy guarantee).\n"
                "Would send ONLY this text (%d bytes):\n"
                "  \"%s\"\n"
                "Not sent: earlier messages, documents, workspace prompt, any earlier findings.\n"
                "Allowance left: %d this hour, %d today.\n"
                "The answer is saved as a DRAFT and is not reused until the owner approves it.\n"
                "%s\n"
                "\n"
                "yes %s\n"
                "\n"
                "Any other reply sends nothing." % (len(query.encode("utf8")), query, hour, day, ask, code))
        return text, {"status": "confirmation_required", "outcome": outcome,
                      "authority": "Nothing sent. Confirmation code is single-use."}

    def confirm(self, code, messages, context=""):
        """'yes <code>' for a research offer: rebuild the exact text from the earlier request, send once, save DRAFT."""
        from .router import research_topic
        if _contains_marker(messages, context):                        # before anything else, as in external.py
            fail("EXTERNAL_CONFIDENTIAL")
        if self.external is None or self._real_provider():             # 4 Dec: an older fake code never reaches OpenAI
            fail("RESEARCH_EXTERNAL_FAKE_ONLY")
        entry = self.external.research_entry(code)
        users = [m["content"] for m in messages[:-1] if isinstance(m, dict) and m.get("role") == "user"
                 and isinstance(m.get("content"), str)]
        earlier = [t for t in users if not t.strip().lower().startswith(("yes ", "confirm "))]
        key = research_topic(earlier[-1]) if earlier else None
        if key is None or sha(key) != entry.get("topic_sha256"):
            fail("EXTERNAL_CODE_REQUEST_MISMATCH")
        previous_id = None
        if entry.get("mode") == "stale":
            base = self.store.get(entry.get("previous_id"))
            if base is None or base["status"] != "approved":       # revoked or superseded since the offer
                fail("RESEARCH_BASE_NOT_USABLE")
            previous_id, cutoff = base["id"], base["content"]["search_to"]
            query = update_query(key, cutoff)
        else:
            cutoff, query = None, new_query(key)
        return self._send_and_save(code, key, query, previous_id, cutoff)

    def _send_and_save(self, code, key, query, previous_id, cutoff):
        answer = self.external.research_send(code, query)          # exactly one call, single-use code
        today = self.store.clock().date().isoformat()
        content = {"topic_key": key, "topic_text": key, "data_class": "fake-external", "researched_on": today,
                   "search_from": cutoff, "search_to": today,
                   "sources": [{"title": "FAKE external provider (Development)", "source_date": today, "accessed": today,
                                "passage": answer, "passage_sha256": sha(answer)}],
                   "findings": [answer], "contradictions": "", "limits": DRAFT_LIMITS, "confidence": "unchecked"}
        record, _ = self.store.save_draft(content, lane="external-fake", previous_id=previous_id)
        text = ("UNCHECKED EXTERNAL ANSWER (FAKE provider in Development; no real external service):\n\n" + answer +
                "\n\nSaved as DRAFT research record %s for %s%s. Not reused until the owner approves it:\n"
                "approve-research %s %s" % (record["id"], key, " (update of %s)" % previous_id if previous_id else "",
                                            record["id"], record["artifact_sha"]))
        return text, {"status": "draft_saved", "record_id": record["id"], "previous_id": previous_id,
                      "authority": "Unchecked external draft (fake provider); grants no approval."}
