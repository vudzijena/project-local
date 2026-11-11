"""I11 desktop: python -B -m src.project_local.receipt_desktop."""

import json
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from .procedure_desktop import ProcedureWindow
from .receipts import ReceiptModel


class ReceiptWindow(ProcedureWindow):
    def __init__(self, root, model=None, *, test_label=None):
        self.viewer = None
        super().__init__(root, model if model is not None else ReceiptModel(), test_label=test_label)
        root.title("Project Local — CSV action receipt" + (" — " + test_label if test_label else ""))
        frame = ttk.Frame(self.outer)
        frame.grid(row=11, column=0, sticky="ew", pady=(5, 0))
        frame.columnconfigure(0, weight=1)
        self.receipt_text = tk.StringVar()
        ttk.Label(frame, textvariable=self.receipt_text).grid(row=0, column=0, sticky="w")
        self.receipt_button = ttk.Button(frame, text="View / copy last receipt", command=self.view_receipt)
        self.receipt_button.grid(row=0, column=1)
        self.update_receipt()

    def receipt_json(self):
        receipt = self.model.backend.last_receipt
        return json.dumps(receipt, indent=2, sort_keys=True) if receipt is not None else "No action receipt."

    def update_receipt(self):
        receipt = self.model.backend.last_receipt
        if hasattr(self, "receipt_text"):
            if receipt is None:
                text = "Receipt: no action measured"
            else:
                elapsed = receipt["elapsed_seconds"]
                timing = f"{elapsed:.6f}s" if isinstance(elapsed, (float, int)) else "unknown"
                text = (f"Last action: {receipt['outcome']} | calculations {receipt['action_calculations']} | "
                        f"AI calls {receipt['application_ai_calls']} | {timing}")
            self.receipt_text.set(text)
        if self.viewer is not None and self.viewer.winfo_exists():
            self.show(self.receipt_body, self.receipt_json())

    def render(self):
        super().render()
        self.update_receipt()

    def view_receipt(self):
        if self.viewer is not None and self.viewer.winfo_exists():
            self.update_receipt()
            self.viewer.lift()
            return
        self.viewer = tk.Toplevel(self.root)
        self.viewer.title("Last-action receipt — grants no approval")
        self.receipt_body = ScrolledText(self.viewer, width=92, height=24, wrap="word")
        self.receipt_body.pack(fill="both", expand=True)
        ttk.Button(self.viewer, text="Copy receipt", command=self.copy_receipt).pack(pady=6)
        self.update_receipt()

    def copy_receipt(self):
        # Read only the current redacted/authorized in-memory view. No lifecycle call.
        self.root.clipboard_clear()
        self.root.clipboard_append(self.receipt_json())


def main():
    from .integrated_desktop import IntegratedWindow
    root = tk.Tk()
    IntegratedWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
