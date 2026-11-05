"""Reuse the I7 review UI and backend only for the disposable I9 source task."""

from pathlib import Path
import os

from . import inspection_restore as restore
from .app import Blocked
from .csv_totals import CsvApp
from .procedure import ProcedureBackend, ProcedureCsvApp, ProcedureModel


class ExportSourceApp(ProcedureCsvApp):
    @property
    def state_root(self):
        return restore.WORK

    def __init__(self, work, *, create=False, readonly=False):
        folder = restore.checked_path(restore.WORK / restore.SOURCE)
        if Path(work) != folder:
            raise Blocked("Expected the assigned disposable I9 source store.")
        db = folder / "state.sqlite3"
        if db.is_symlink() or (not db.exists() and folder.exists() and any(folder.iterdir())):
            raise Blocked("Ambiguous disposable source store; no replacement.")
        CsvApp.__init__(self, folder, create=create, readonly=readonly)


class ExportSourceBackend(ProcedureBackend):
    app_type = ExportSourceApp
    input_id = "office-v1"

    @property
    def boundary(self):
        return restore.WORK

    def __init__(self):
        super().__init__(restore.checked_path(restore.WORK / restore.SOURCE))


def prepare():
    if os.name != "nt":
        raise restore.RestoreBlocked("Inspection restore walkthrough is scoped to Windows.")
    import tkinter as tk
    from .procedure_desktop import ProcedureWindow

    root = tk.Tk()
    window = ProcedureWindow(root, ProcedureModel(ExportSourceBackend()))
    window.input_box.configure(values=("office-v1",))
    root.title("Project Local — disposable I9 office CSV source")
    root.mainloop()
