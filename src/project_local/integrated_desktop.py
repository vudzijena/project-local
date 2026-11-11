"""One explicit single-flight I13 desktop; no live calls enabled by default."""

import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .app import Blocked, SOURCE_VERSION
from .procedure import INPUTS
from .receipt_desktop import ReceiptWindow
from .integrated_model import CSV, MEETING, IntegratedModel


class IntegratedWindow(ReceiptWindow):
    def __init__(self, root, model=None, *, test_label=None):
        self.busy = False
        self.completions = queue.Queue()
        self.worker_thread = None
        super().__init__(root, model if model is not None else IntegratedModel(), test_label=test_label)
        root.title("Skarva — registered CSV and meeting tasks" + (" — " + test_label if test_label else ""))
        for child in self.outer.winfo_children():
            row = int(child.grid_info().get("row", -1))
            if isinstance(child, ttk.Label):
                labels = {0: "Skarva / registered local tasks",
                          1: "Decimal CSV or separately released local meeting summary; no model choice.",
                          9: "Selection clears confirmation. No automatic calls, retries or model-worker cancellation."}
                if row in labels:
                    child.configure(text=labels[row])
            elif isinstance(child, ttk.Panedwindow) and row == 6:
                frames = child.winfo_children()
                frames[0].configure(text="Registered source — inspect before approval")
                frames[1].configure(text="Final artifact — read-only display; review exact bytes")
        self.checkbox.configure(text="I personally reviewed this selected source and exact result bytes.")
        selector = ttk.Frame(self.outer)
        selector.grid(row=12, column=0, sticky="ew", pady=(5, 0))
        ttk.Label(selector, text="Task").pack(side="left")
        self.task_kind = tk.StringVar(value=CSV)
        self.task_kind_box = ttk.Combobox(selector, textvariable=self.task_kind,
                                          values=(CSV, MEETING), state="readonly", width=22)
        self.task_kind_box.pack(side="left", padx=8)
        self.task_kind.trace_add("write", self.task_kind_changed)
        ttk.Label(selector, text="Live generation: UNRELEASED by default; result approval is separate.").pack(side="left")
        self.buttons["Request totals"].configure(text="Request selected task", command=self.request_selected)
        root.protocol("WM_DELETE_WINDOW", self.close_requested)

    def selection_locked(self):
        if self.busy:
            self.task_kind.set(self.model.backend.task)
            self.input_var.set(self.model.backend.input_id)
            self.actor.set(self.model.actor)
            return True
        return False

    def task_kind_changed(self, *unused):
        if self.selection_locked():
            return
        self.model.select_task(self.task_kind.get())
        self.input_box.configure(values=tuple(INPUTS) if self.model.backend.task == CSV else (SOURCE_VERSION,))
        self.input_var.set(self.model.backend.input_id)
        self.clear_confirmation()
        self.render()
        self.apply_task_controls()
        self.procedure_text.set("Procedure: not loaded" if self.model.backend.task == CSV else
                                "Summary: CSV procedure not applicable; live release required.")

    def actor_changed(self, *unused):
        if self.busy:
            if self.actor.get() != self.model.actor:
                self.actor.set(self.model.actor)
            return
        super().actor_changed(*unused)

    def input_changed(self, *unused):
        if self.busy:
            if self.input_var.get() != self.model.backend.input_id:
                self.input_var.set(self.model.backend.input_id)
            return
        super().input_changed(*unused)

    def set_busy(self, value):
        self.busy = value
        # All lifecycle/selection controls are locked while the explicit action runs.
        def walk(widget):
            for child in widget.winfo_children():
                if isinstance(child, (ttk.Button, ttk.Checkbutton, ttk.Entry, ttk.Combobox)):
                    if value:
                        child.state(["disabled"])
                    else:
                        child.state(["!disabled"])
                walk(child)
        walk(self.outer)
        if not value:
            self.profile_box.configure(state="readonly")
            self.task_box.configure(state="readonly")
            self.input_box.configure(state="readonly")
            self.task_kind_box.configure(state="readonly")
            self.update_approval()
            self.apply_task_controls()

    def apply_task_controls(self):
        if not hasattr(self, "task_kind_box"):
            return
        for child in self.outer.winfo_children():
            if isinstance(child, ttk.LabelFrame):
                for control in child.winfo_children():
                    if isinstance(control, ttk.Button) and control.cget("text") in (
                            "Review / approve procedure", "Revoke procedure"):
                        control.state(["disabled"] if self.model.backend.task == MEETING or self.busy else ["!disabled"])

    def request_selected(self):
        if self.busy:
            return
        if self.model.backend.task == CSV:
            self.perform(self.model.request)
            return
        self.clear_confirmation()
        self.model.invalidate()
        self.set_busy(True)
        self.outcome.set("Explicit summary request in progress. Client timeout does not stop the shared model worker.")

        def run():
            try:
                self.model.request()
                self.completions.put(None)
            except Exception as error:
                self.completions.put(error)

        self.worker_thread = threading.Thread(target=run, name="i13-explicit-summary", daemon=False)
        self.worker_thread.start()
        self.root.after(25, self.poll_completion)

    def poll_completion(self):
        try:
            error = self.completions.get_nowait()
        except queue.Empty:
            self.root.after(25, self.poll_completion)
            return
        self.worker_thread.join()
        if error is not None:
            self.model.blocked(str(error) if isinstance(error, Blocked) else "Summary action failed; preserve state, no retry.")
        self.set_busy(False)
        self.clear_confirmation()
        self.render()
        self.refresh_procedure()

    def perform(self, operation):
        if self.busy:
            return None
        return super().perform(operation)

    def close_requested(self):
        if self.busy:
            messagebox.showinfo("Request remains outstanding",
                                "The request is still outstanding. Closing HTTP/UI cannot prove model-worker cessation. "
                                "Keep this window open for the bounded result; no automatic retry.", parent=self.root)
            return
        self.root.destroy()
