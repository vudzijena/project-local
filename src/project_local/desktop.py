"""CSV-only Tk desktop. Launch: python -B -m src.project_local.desktop."""

import json
import sqlite3
import tkinter as tk
from datetime import datetime, timedelta, timezone
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from .app import Blocked
from .desktop_model import CONFIRMATION, DesktopModel


class DesktopWindow:
    def __init__(self, root, model=None, *, test_label=None):
        self.root = root
        self.model = model if model is not None else DesktopModel()
        root.title("Project Local — Supplies CSV" + (" — " + test_label if test_label else ""))
        width = min(1120, root.winfo_screenwidth() - 80)
        height = min(820, root.winfo_screenheight() - 90)
        root.geometry(str(width) + "x" + str(height) + "+20+20")
        root.minsize(min(900, width), min(700, height))
        self.actor = tk.StringVar(value=self.model.actor)
        self.task = tk.StringVar(value="")
        self.expiry = tk.StringVar()
        self.phrase = tk.StringVar()
        self.checked = tk.BooleanVar(value=False)
        self.outcome = tk.StringVar(value=self.model.outcome)
        self.saved_status = tk.StringVar(value="Approval status: not loaded")
        self.counters = tk.StringVar(value="Stored calculations / model dispatches / responses: not loaded")
        outer = ttk.Frame(root, padding=16)
        self.outer = outer
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(6, weight=1)
        ttk.Label(outer, text="Project Local  /  Supplies CSV", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(outer, text="Offline Decimal workflow · registered fictional input · no AI").grid(row=1, column=0, sticky="w", pady=(2, 8))
        if test_label:
            ttk.Label(outer, text=test_label + " — disposable state; test approvals are SIMULATED, not owner authority.",
                      foreground="#8a3b00").grid(row=2, column=0, sticky="w", pady=(0, 6))
        choices = ttk.Frame(outer)
        choices.grid(row=3, column=0, sticky="ew", pady=5)
        ttk.Label(choices, text="Fictional profile (not a login)").pack(side="left")
        self.profile_box = ttk.Combobox(choices, textvariable=self.actor, values=("alice", "bob"), state="readonly", width=10)
        self.profile_box.pack(side="left", padx=(8, 24))
        ttk.Label(choices, text="Saved task").pack(side="left")
        self.task_box = ttk.Combobox(choices, textvariable=self.task, state="readonly", width=48)
        self.task_box.pack(side="left", padx=8, fill="x", expand=True)
        actions = ttk.Frame(outer)
        actions.grid(row=4, column=0, sticky="ew", pady=(6, 10))
        self.buttons = {}
        for label, operation in (("Request totals", self.model.request), ("Load saved status", self.model.load),
                                 ("Review selected", self.model.review), ("Repeat approved", self.model.repeat),
                                 ("Revoke", self.model.revoke)):
            button = ttk.Button(actions, text=label, command=lambda action=operation: self.perform(action))
            button.pack(side="left", padx=(0, 8))
            self.buttons[label] = button
        status = ttk.LabelFrame(outer, text="Outcome and saved state", padding=9)
        status.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(status, textvariable=self.outcome, wraplength=1070).pack(anchor="w")
        ttk.Label(status, textvariable=self.saved_status).pack(anchor="w", pady=2)
        ttk.Label(status, textvariable=self.counters).pack(anchor="w")
        texts = ttk.Panedwindow(outer, orient="horizontal")
        texts.grid(row=6, column=0, sticky="nsew")
        source_frame = ttk.LabelFrame(texts, text="Registered source — inspect before approval", padding=5)
        draft_frame = ttk.LabelFrame(texts, text="CSV artifact — editable file, read-only display", padding=5)
        texts.add(source_frame, weight=1)
        texts.add(draft_frame, weight=1)
        self.source = ScrolledText(source_frame, height=9, width=48, wrap="none", font=("Consolas", 10))
        self.draft = ScrolledText(draft_frame, height=9, width=48, wrap="none", font=("Consolas", 10))
        self.source.pack(fill="both", expand=True)
        self.draft.pack(fill="both", expand=True)
        provenance = ttk.LabelFrame(outer, text="Reviewed hashes and processing provenance", padding=5)
        provenance.grid(row=7, column=0, sticky="ew", pady=9)
        self.provenance = ScrolledText(provenance, height=5, wrap="word", font=("Consolas", 9))
        self.provenance.pack(fill="x")
        approval = ttk.LabelFrame(outer, text="Explicit approval — review first; nothing is approved automatically", padding=9)
        approval.grid(row=8, column=0, sticky="ew")
        self.checkbox = ttk.Checkbutton(approval, text="I personally reviewed this selected source and CSV.", variable=self.checked)
        self.checkbox.grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Label(approval, text="Type exactly: " + CONFIRMATION).grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 2))
        self.confirm_entry = ttk.Entry(approval, textvariable=self.phrase)
        self.confirm_entry.grid(row=2, column=0, columnspan=3, sticky="ew")
        ttk.Label(approval, text="Future expiry (ISO timestamp with timezone)").grid(row=3, column=0, sticky="w", pady=(7, 2))
        self.expiry_entry = ttk.Entry(approval, textvariable=self.expiry, width=40)
        self.expiry_entry.grid(row=4, column=0, sticky="ew")
        self.expiry_button = ttk.Button(approval, text="Set expiry +24h", command=self.set_expiry)
        self.expiry_button.grid(row=4, column=1, padx=8)
        self.approve_button = ttk.Button(approval, text="Approve reviewed bytes", command=self.approve)
        self.approve_button.grid(row=4, column=2)
        approval.columnconfigure(0, weight=1)
        ttk.Label(outer, text="Selection changes clear confirmation. Recovered/old tasks and live summaries are outside this window.",
                  wraplength=1000).grid(row=9, column=0, sticky="w", pady=(9, 0))
        self.actor.trace_add("write", self.actor_changed)
        self.task.trace_add("write", self.task_changed)
        for variable in (self.checked, self.phrase, self.expiry):
            variable.trace_add("write", lambda *unused: self.update_approval())
        self.render()  # widgets only; no backend operation on launch/reopen

    def clear_confirmation(self):
        self.checked.set(False)
        self.phrase.set("")
        self.expiry.set("")

    def actor_changed(self, *unused):
        if self.model.select(self.actor.get(), None):
            self.task_box.configure(values=())
            self.task.set("")
            self.clear_confirmation()
            self.render()

    def task_changed(self, *unused):
        if self.model.select(self.actor.get(), self.task.get() or None):
            self.clear_confirmation()
            self.render()

    def set_expiry(self):
        self.expiry.set((datetime.now(timezone.utc) + timedelta(hours=24)).isoformat())

    def update_approval(self):
        ready = (self.model.pending is not None and self.checked.get()
                 and self.phrase.get() == CONFIRMATION and bool(self.expiry.get().strip()))
        self.approve_button.configure(state="normal" if ready else "disabled")

    @staticmethod
    def show(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def render(self):
        self.task_box.configure(values=tuple(item["id"] for item in self.model.tasks))
        if self.task.get() != (self.model.selected or ""):
            self.task.set(self.model.selected or "")
        self.outcome.set(self.model.outcome)
        status = self.model.status
        self.saved_status.set("Saved approval state: " +
                              (status["status"] + (" · expires " + status["approval_expires"] if status.get("approval_expires") else "")
                               if status else "not loaded / not delivered"))
        self.counters.set("Stored calculations: {calculations}   Model dispatches: {dispatches}   Responses: {responses}".format(**status)
                          if status else "Stored calculations / model dispatches / responses: not loaded / not delivered")
        shown = self.model.display
        self.show(self.source, shown.get("source", ""))
        self.show(self.draft, shown.get("draft", ""))
        details = {key: shown[key] for key in ("source_sha256", "artifact_sha256", "provenance") if key in shown}
        summary = ("source_sha256: " + details.get("source_sha256", "not reviewed") + "\n"
                   + "artifact_sha256: " + details.get("artifact_sha256", "not reviewed") + "\n"
                   + "Processing provenance (scroll for details):\n"
                   + json.dumps(details.get("provenance", {}), indent=2, sort_keys=True))
        self.show(self.provenance, summary if details else "Review the current selection to inspect source, CSV and exact hashes.")
        self.update_approval()

    def perform(self, operation):
        try:
            result = operation()
        except (Blocked, OSError, ValueError, TypeError, KeyError, sqlite3.Error) as error:
            self.model.blocked(str(error) if isinstance(error, Blocked) else type(error).__name__ + "; preserve state, no retry")
            result = None
        self.clear_confirmation()
        self.render()
        return result

    def approve(self):
        return self.perform(lambda: self.model.approve(self.expiry.get(), self.checked.get(), self.phrase.get()))


def main():
    root = tk.Tk()
    DesktopWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
