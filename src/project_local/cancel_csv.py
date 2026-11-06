"""Windows supplies worker. Ctrl+C cancels only the directly owned child."""

import argparse
from contextlib import contextmanager, closing
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from . import checkpoint as cp
from .app import App, Blocked, ROOT

WORK = ROOT / ".local/project-local/increment-10"
STOP_SECONDS = 5.0


class CancelApp(cp.CheckpointApp):
    @property
    def state_root(self):
        return WORK


class CancelRecovery(cp.Recovery):
    app_type = CancelApp

    @property
    def state_root(self):
        return WORK


class ChildRecovery(CancelRecovery):
    """Private worker: parent holds WriterLock until this child has exited."""

    @contextmanager
    def operation(self, actor, *, create=False, readonly=False):
        self.permission(actor)
        with closing(self.app_type(self.work, create=create, readonly=readonly)) as app:
            yield app


def worker(work, parent_pid):
    if os.name != "nt" or os.getppid() != parent_pid:
        raise Blocked("No directly owning Windows parent.")
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        result = ChildRecovery(Path(work)).execute("alice", "request")
        print(json.dumps(result), flush=True)
    except Blocked as error:
        print("Blocked: " + str(error), file=sys.stderr, flush=True)
        return 1
    return 0


def effects(work, actor):
    """Read only after confirmed exit, under the still-held parent writer lock."""
    if not (work / "state.sqlite3").exists():
        return {"effect": "no_result_exists", "next": "explicit review before new work"}
    service = CancelRecovery(work)
    with closing(CancelApp(work, readonly=True)) as app:
        row = service.task(app, actor, required=False)
        if row is None:
            return {"effect": "no_result_exists", "next": "explicit review before new work"}
        base = {"id": row["id"], "stored_status": row["status"], "approved": False}
        if row["approval"] is not None or row["status"] == "approved":
            raise Blocked("Unexpected approval; preserve state for review.")
        if row["status"] not in ("prepared", "draft"):
            if app.artifact(row["id"]).exists():
                raise Blocked("Ambiguous publication; preserve state for review.")
            return dict(base, effect="no_result_exists",
                        next="incomplete task; explicit review, no automatic retry or recovery")
        data = service.checkpoint(app, actor, row)
        if app.artifact(row["id"]).exists():
            if app.read(app.artifact(row["id"])) != data:
                raise Blocked("Publication mismatch; preserve state for review.")
            return dict(base, effect="publication_completed",
                        next="explicit recovery to finalize" if row["status"] == "prepared"
                        else "explicit review; result remains unapproved")
        return dict(base, effect="checkpoint_needs_explicit_recovery", next="explicit recover command only")


class Controller:
    def __init__(self, actor, work=None):
        cp.Recovery.permission(actor)
        if os.name != "nt":
            raise Blocked("Cancellation is scoped to Windows.")
        self.actor = actor
        self.work = Path(work if work is not None else WORK / "supplies-v1").resolve()
        if not self.work.is_relative_to(WORK.resolve()):
            raise Blocked("Cancellation state outside increment-10.")
        self.process = None
        self.lock = None
        self.requested_at = None
        self.report = None
        self.early_cancel = False

    def start(self):
        if self.process is not None:
            raise Blocked("Controller already owns a worker; no replacement.")
        previous = signal.signal(signal.SIGINT, lambda *unused: setattr(self, "early_cancel", True))
        try:
            return self._start_owned()
        finally:
            signal.signal(signal.SIGINT, previous)

    def _start_owned(self):
        self.work.mkdir(parents=True, exist_ok=True)
        self.lock = cp.WriterLock(self.work)
        self.lock.__enter__()
        try:
            # Validate existing state before child launch; never turn a stopped
            # incomplete task into replacement work.
            if (self.work / "state.sqlite3").exists():
                raise Blocked("Existing task; use explicit review/recovery, no new worker.")
            if any(p.name != ".writer.lock" for p in self.work.iterdir()):
                raise Blocked("Ambiguous source state; no worker.")
            code = "from src.project_local.cancel_csv import worker; import sys; sys.exit(worker(sys.argv[1],int(sys.argv[2])))"
            self.process = self.launch([sys.executable, "-B", "-c", code, str(self.work), str(os.getpid())])
        except BaseException:
            self._release()
            raise
        return self.process.pid

    def launch(self, command):
        return subprocess.Popen(command, cwd=ROOT, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)

    def _release(self):
        if self.lock is not None:
            self.lock.__exit__(None, None, None)
            self.lock = None

    def _confirmed(self):
        if self.process.poll() is None:
            raise Blocked("Worker exit not confirmed; writer exclusion retained.")
        confirmed_at = time.monotonic()
        elapsed = confirmed_at - self.requested_at if self.requested_at is not None else None
        try:
            outcome = effects(self.work, self.actor)
            self.report = dict(outcome, worker_pid=self.process.pid, exit_code=self.process.returncode,
                               worker_exit_confirmed=True, cancellation_requested=self.requested_at is not None,
                               cancel_requested_monotonic=self.requested_at, exit_confirmed_monotonic=confirmed_at,
                               stop_seconds=elapsed, within_five_seconds=elapsed <= STOP_SECONDS if elapsed is not None else None)
            return self.report
        finally:
            self._release()

    def cancel(self):
        if self.report is not None:
            return self.report
        if self.process is None:
            return {"status": "no_active_worker", "effects": "none"}
        if self.requested_at is None:
            self.requested_at = time.monotonic()
            if self.process.poll() is None:
                try:
                    self.process.terminate()
                except OSError:
                    if self.process.poll() is None:
                        return {"status": "cancellation_unconfirmed", "worker_exit_confirmed": False,
                                "worker_pid": self.process.pid, "effects": "unknown",
                                "next": "termination request failed; block further work; writer exclusion retained"}
        while True:
            remaining = STOP_SECONDS - (time.monotonic() - self.requested_at)
            try:
                self.process.wait(timeout=max(0, remaining))
                return self._confirmed()
            except KeyboardInterrupt:
                continue  # repeated cancellation does not restart the deadline
            except subprocess.TimeoutExpired:
                return {"status": "cancellation_unconfirmed", "worker_exit_confirmed": False,
                        "worker_pid": self.process.pid, "stop_seconds": time.monotonic() - self.requested_at,
                        "effects": "unknown", "next": "block further work; writer exclusion retained"}

    def wait(self):
        if self.early_cancel:
            result = self.cancel()
            if result.get("worker_exit_confirmed"):
                return result
            print(json.dumps(result), flush=True)
        while True:
            try:
                self.process.wait(timeout=0.1)
                return self._confirmed()
            except subprocess.TimeoutExpired:
                continue  # Windows signals are handled between bounded waits
            except KeyboardInterrupt:
                result = self.cancel()
                if result.get("worker_exit_confirmed"):
                    return result
                print(json.dumps(result), flush=True)
                # Keep ownership and exclusion even after the five-second miss.
                # Do not report stopped or inspect effects until exit is confirmed.


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor", required=True)
    parser.add_argument("command", choices=("run", "status", "review", "recover"))
    args = parser.parse_args(argv)
    try:
        cp.Recovery.permission(args.actor)
        if args.command == "run":
            controller = Controller(args.actor)
            pid = controller.start()
            try:
                print(json.dumps({"status": "running", "worker_pid": pid, "cancel": "Ctrl+C"}), flush=True)
                result = controller.wait()
            except KeyboardInterrupt:
                result = controller.cancel()
                if not result.get("worker_exit_confirmed"):
                    print(json.dumps(result), flush=True)
                    result = controller.wait()
        else:
            result = CancelRecovery(WORK / "supplies-v1").execute(args.actor, args.command)
    except (Blocked, OSError, ValueError, TypeError, KeyError) as error:
        print("Blocked: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
