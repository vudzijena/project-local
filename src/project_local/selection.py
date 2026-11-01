"""Increment 3: fixed goals, permission and exact reuse before new processing.

No live client, metadata request, schema migration or automatic replacement work.
Existing I1/I2 stores are opened read-only; only isolated new CSV work is mutable.
"""

from contextlib import closing

from . import csv_totals, ollama
from .app import App, Blocked, ROOT
from .lifecycle import Qwen25Context, check_context, check_review

CSV_GOAL = "total registered supplies CSV"
SUMMARY_GOAL = "summarize registered meeting"
WORK = ROOT / ".local/project-local/increment-3"


class SelectorCsvApp(csv_totals.CsvApp):
    """Construct the existing processor ONLY after all prior lookups find none."""

    @property
    def state_root(self):
        return WORK


class CsvStore(csv_totals.CsvApp):
    """Read-only metadata adapter; does NOT construct CsvApp's processor/store."""

    def __init__(self, work):
        if work.resolve() not in (csv_work().resolve(), csv_totals.WORK.resolve()):
            raise Blocked("Unknown registered CSV store.")
        self.input_id = "supplies-v1"
        App.__init__(self, work=work, source=csv_totals.INPUTS[self.input_id].path,
                     existing=True, readonly=True)
        try:
            if self.db.execute("PRAGMA user_version").fetchone()[0] != 2:
                raise Blocked("CSV state schema mismatch; no migration or fallback.")
        except Exception:
            self.close()
            raise


def permission(actor):
    if actor != "alice":
        raise Blocked("Denied: missing or unauthorized fictional profile.")


def select(goal, input_id):
    if goal == CSV_GOAL and input_id == "supplies-v1":
        return "csv"
    if goal == SUMMARY_GOAL and input_id == "ALICE-MEETING-V1":
        return "summary"
    raise Blocked("Clarification required: choose an exact supported goal and registered input.")


def csv_work():
    return WORK / "csv"


def present(work):
    if (work / "state.sqlite3").exists():
        return True
    if work.exists() and any(work.iterdir()):
        raise Blocked("Incomplete prior store; review required, no fallback.")
    return False


def csv_prior(actor, input_id=None, request_id=None):
    permission(actor)
    # Check isolated current work first; never bypass an ineligible prior result.
    for work in (csv_work(), csv_totals.WORK):
        if not present(work):
            continue
        with closing(CsvStore(work)) as app:
            app.metadata()
            if app.db.execute("SELECT 1 FROM requests r JOIN totals_runs t ON r.id=t.id "
                              "WHERE r.actor IS NULL OR r.actor!=? OR t.input_id IS NULL "
                              "OR t.input_id NOT IN ('supplies-v1','malformed-v1') LIMIT 1",
                              (actor,)).fetchone() is not None:
                raise Blocked("Unexpected CSV ownership/input; review required, no fallback.")
            if app.db.execute("SELECT 1 FROM requests r LEFT JOIN totals_runs t ON r.id=t.id "
                              "WHERE t.id IS NULL LIMIT 1").fetchone() is not None:
                raise Blocked("Incomplete CSV accounting; review required, no fallback.")
            if app.db.execute("SELECT 1 FROM totals_runs t LEFT JOIN requests r ON r.id=t.id "
                              "WHERE r.id IS NULL LIMIT 1").fetchone() is not None:
                raise Blocked("Orphaned CSV accounting; review required, no fallback.")
            if request_id is None:
                row = app.db.execute(
                    "SELECT r.id FROM requests r JOIN totals_runs t ON r.id=t.id "
                    "WHERE r.actor=? AND t.input_id=? ORDER BY r.rowid DESC LIMIT 1",
                    (actor, input_id)).fetchone()
            else:
                row = app.db.execute(
                    "SELECT r.id FROM requests r JOIN totals_runs t ON r.id=t.id "
                    "WHERE r.actor=? AND r.id=? AND t.input_id='supplies-v1'",
                    (actor, request_id)).fetchone()
            if row is not None:
                return work, row["id"]
    return None


def decision(result, route, reason, calculations=0):
    return dict(result, selected_route=route, decision_reason=reason,
                request_work={"reuse": int(result["status"] == "reused"),
                              "calculations": calculations,
                              "model_dispatches": 0, "model_responses": 0,
                              "model_initializations": 0, "runtime_metadata_calls": 0})


def summary_prior(actor):
    permission(actor)
    work = ollama.QWEN25_STATE
    if not present(work):
        return None
    with closing(App(work=work, client=Qwen25Context(), existing=True, readonly=True)) as app:
        app.metadata()
        row = app.db.execute("SELECT id FROM requests WHERE actor=? ORDER BY rowid DESC LIMIT 1",
                             (actor,)).fetchone()
        if row is None:
            # Rows for an unexpected actor are not evidence of an empty store.
            if app.db.execute("SELECT 1 FROM requests LIMIT 1").fetchone() is not None:
                raise Blocked("Unexpected summary ownership; review required, no fallback.")
            return None
        check_context(app, actor, row["id"])
        return app.repeat(actor, row["id"])


def request(actor, goal, input_id):
    permission(actor)  # Before opening stores, protected reads or processor work.
    route = select(goal, input_id)
    if route == "csv":
        prior = csv_prior(actor, input_id=input_id)
        if prior is not None:
            with closing(CsvStore(prior[0])) as app:
                return decision(app.repeat(actor, prior[1]), "approved-result",
                                "Permitted exact approved CSV result; no new processing.")
        with closing(SelectorCsvApp(csv_work(), create=True)) as app:
            result = app.request(actor, "csv-totals", input_id)
            return decision(result, "ordinary-python-decimal",
                            "No prior result; fixed Decimal processor selected.", 1)
    prior = summary_prior(actor)
    if prior is not None:
        return decision(prior, "approved-result",
                        "Permitted exact approved summary; no new processing.")
    return decision({"status": "approval_required", "approved": False,
                     "required_release": ollama.QWEN25_RELEASE_ID}, "local-ai",
                    "No prior result; fixed local summary route needs separate human live-attempt approval. No dispatch.")


def lifecycle(actor, goal, command, request_id, *, source_sha=None, artifact_sha=None,
              expires=None, confirmation=None):
    permission(actor)
    if command not in ("review", "status", "repeat", "approve", "revoke"):
        raise Blocked("Unknown selector lifecycle operation.")
    if goal == CSV_GOAL:
        prior = csv_prior(actor, request_id=request_id)
        if prior is None:
            raise Blocked("Unknown selector CSV request.")
        if command in ("approve", "revoke") and prior[0] != csv_work():
            raise Blocked("Earlier accepted state is read-only through the selector.")
        constructor = SelectorCsvApp if command in ("approve", "revoke") else CsvStore
        with closing(constructor(prior[0])) as app:
            if command == "approve":
                return app.approve(actor, request_id, source_sha, artifact_sha, expires, confirmation)
            return getattr(app, command)(actor, request_id)
    if goal != SUMMARY_GOAL or command not in ("review", "status", "repeat"):
        raise Blocked("Selector summary lifecycle is read-only; no approval or revocation changes.")
    with closing(App(work=ollama.QWEN25_STATE, client=Qwen25Context(), existing=True, readonly=True)) as app:
        check_context(app, actor, request_id)
        result = getattr(app, command)(actor, request_id)
        if command == "review":
            check_review(app, app.row(actor, request_id), result)
        return result
