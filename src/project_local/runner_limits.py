"""Runner limits that are easy to test without starting the HTTP server.

RunCap: the request cap counts requests made in THIS run of the runner, not every request ever stored
in requests.json. Before this, the cap compared the lifetime total with 1000, so once 1000 requests had
been stored every later request got HTTP 429 until the state was reset.
"""

REQUEST_CAP = 1000


class RunCap:
    def __init__(self, stored_at_start, limit=REQUEST_CAP):
        self.start = int(stored_at_start)
        self.limit = int(limit)

    def used(self, stored_now):
        return max(0, int(stored_now) - self.start)

    def allow(self, stored_now):
        return self.used(stored_now) < self.limit


# 2 Dec 2026 (owner): the in-process FAKE external provider may run only in Development or Testing. Same idea as the
# seed guard (SEED_DEVELOPMENT_OR_TESTING_ONLY): an allow-list of folder names, so Production (Project-Local) and any
# other or renamed folder refuses. Checked before Ollama, before listening and before any state is read.
FAKE_ALLOWED_FOLDERS = ("Project-Local-dev", "Project-Local-test")


def external_fake_refusal(folder_name, env_value):
    """None if the runner may start; otherwise the STOP message to print before exiting."""
    if env_value is None or env_value == "":
        return None
    if env_value != "fake":
        return ("STOP: EXTERNAL_SETTING_REJECTED. SKARVA_EXTERNAL must be unset (or 'fake' in Development/Testing only). "
                "Nothing started. Close this window, open a new PowerShell window and start again.")
    if folder_name not in FAKE_ALLOWED_FOLDERS:
        return ("STOP: EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY. SKARVA_EXTERNAL=fake is set in this window, but this "
                "folder (%s) is not Development or Testing. Nothing started. Close this window, open a NEW PowerShell "
                "window (the variable will not be set there) and start Skarva again." % folder_name)
    return None
