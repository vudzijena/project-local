"""I7 desktop entry point: python -B -m src.project_local.procedure_desktop."""

import json
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from .app import Blocked
from .desktop import DesktopWindow
from .procedure import CONFIRM_PROCEDURE, INPUTS, ProcedureModel

LOCAL_ERRORS = (Blocked, OSError, ValueError, TypeError, KeyError, sqlite3.Error)


class ProcedureDialog(simpledialog.Dialog):
    def __init__(self, parent, definition, reviewed_hash, approve):
        self.definition, self.reviewed_hash, self.record = definition, reviewed_hash, approve
        super().__init__(parent, title="Review fixed CSV procedure")

    def body(self, frame):
        ttk.Label(frame, text="Procedure approval permits new calculation. It approves no result.").pack(anchor="w")
        view = ScrolledText(frame, width=82, height=23, wrap="word")
        view.pack(fill="both", expand=True)
        view.insert("1.0", "Manifest SHA-256: " + self.reviewed_hash + "\n" +
                    json.dumps(self.definition, indent=2, sort_keys=True))
        view.configure(state="disabled")
        ttk.Label(frame, text="Future expiry (ISO timestamp with timezone)").pack(anchor="w")
        self.expires = ttk.Entry(frame)
        self.expires.pack(fill="x")
        ttk.Label(frame, text="Type exactly: " + CONFIRM_PROCEDURE).pack(anchor="w")
        self.phrase = ttk.Entry(frame)
        self.phrase.pack(fill="x")
        self.error = ttk.Label(frame, foreground="#8a3b00")
        self.error.pack(anchor="w")
        return self.expires

    def buttonbox(self):
        box = ttk.Frame(self)
        box.pack(pady=6)
        self.approve_button = ttk.Button(box, text="Approve reviewed procedure", command=self.ok)
        self.approve_button.pack(side="left", padx=5)
        ttk.Button(box, text="Cancel", command=self.cancel).pack(side="left")
        self.bind("<Escape>", self.cancel)

    def validate(self):
        try:
            self.result = self.record(self.reviewed_hash, self.expires.get(), self.phrase.get())
        except LOCAL_ERRORS as error:
            self.error.configure(text=str(error) if isinstance(error, Blocked) else "Blocked; preserve state.")
            return False
        return True


class ProcedureWindow(DesktopWindow):
    def __init__(self, root, model=None, *, test_label=None):
        super().__init__(root, model if model is not None else ProcedureModel(), test_label=test_label)
        root.title("Project Local — Approved CSV procedure" + (" — " + test_label if test_label else ""))
        controls = ttk.LabelFrame(self.outer, text="Fixed procedure and registered input", padding=6)
        controls.grid(row=10, column=0, sticky="ew")
        self.input_var = tk.StringVar(value=self.model.backend.input_id)
        self.input_box = ttk.Combobox(controls, textvariable=self.input_var,
                                      values=tuple(INPUTS), state="readonly", width=16)
        self.input_box.grid(row=0, column=0, padx=(0, 8))
        self.input_var.trace_add("write", self.input_changed)
        self.procedure_button = ttk.Button(controls, text="Review / approve procedure", command=self.review_procedure)
        self.procedure_button.grid(row=0, column=1, padx=(0, 8))
        ttk.Button(controls, text="Revoke procedure", command=self.revoke_procedure).grid(row=0, column=2)
        self.procedure_text = tk.StringVar(value="Procedure: not loaded")
        ttk.Label(controls, textvariable=self.procedure_text).grid(row=1, column=0, columnspan=3, sticky="w")

    def actor_changed(self, *unused):
        super().actor_changed(*unused)
        self.procedure_text.set("Procedure: not loaded")

    def input_changed(self, *unused):
        self.model.select_input(self.input_var.get())
        self.clear_confirmation()
        self.render()

    def refresh_procedure(self):
        try:
            status = self.model.backend.procedure_status(self.model.actor)
        except LOCAL_ERRORS:
            self.procedure_text.set("Procedure: status not available")
        else:
            self.procedure_text.set("Procedure: " + status["status"] +
                                    (" · expires " + status["expires"] if status["expires"] else ""))

    def render(self):
        super().render()
        label = self.saved_status.get().replace("Saved approval state:", "Result approval state:", 1)
        if self.model.status and self.model.status["status"] == "draft":
            label += " — awaiting review and separate approval"
        self.saved_status.set(label)

    def perform(self, operation):
        result = super().perform(operation)
        self.refresh_procedure()
        return result

    def review_procedure(self):
        actor = self.model.actor
        try:
            definition, reviewed_hash = self.model.backend.review_procedure(actor)
            dialog = ProcedureDialog(self.root, definition, reviewed_hash,
                                     lambda *values: self.model.backend.approve_procedure(actor, *values))
            if dialog.result:
                self.refresh_procedure()
        except LOCAL_ERRORS as error:
            self.model.blocked(str(error) if isinstance(error, Blocked) else "Procedure review unavailable.")
            self.clear_confirmation()
            self.render()

    def revoke_procedure(self):
        def revoke():
            self.model.backend.permission(self.model.actor)
            if messagebox.askyesno("Revoke procedure", "Block new calculations under this procedure approval?\n"
                                   "Existing result approvals stay unchanged.", parent=self.root):
                self.model.backend.revoke_procedure(self.model.actor)
                self.model.invalidate()
                self.model.outcome = "Procedure revoked — existing result approvals unchanged."
        self.perform(revoke)


def main():
    root = tk.Tk()
    ProcedureWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
