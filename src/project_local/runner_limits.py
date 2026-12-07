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
# 4 Dec 2026 (David): SKARVA_EXTERNAL=openai (the real OpenAI provider) used the same allow-list.
# 6 Dec 2026, 22:00 (owner decision, AnythingLLM demo): openai is ALSO allowed in Production (Project-Local).
# fake stays Development/Testing only. Every other gate is unchanged (Public only, tripwire, approved prompt, owner code,
# allowance, 6000-byte cap, 500-token cap, research fake-only).
FAKE_ALLOWED_FOLDERS = ("Project-Local-dev", "Project-Local-test")
OPENAI_ALLOWED_FOLDERS = ("Project-Local-dev", "Project-Local-test", "Project-Local")
ALLOWED_FOLDERS = {"fake": FAKE_ALLOWED_FOLDERS, "openai": OPENAI_ALLOWED_FOLDERS}
EXTERNAL_MODES = tuple(ALLOWED_FOLDERS)


def external_refusal(folder_name, env_value):
    """None if the runner may start; otherwise the STOP message to print before exiting."""
    if env_value is None or env_value == "":
        return None
    if env_value not in EXTERNAL_MODES:
        return ("STOP: EXTERNAL_SETTING_REJECTED. SKARVA_EXTERNAL must be unset, 'fake' (Development/Testing only) or "
                "'openai' (Development/Testing/Production). Nothing started. Close this window, open a new PowerShell "
                "window and start again.")
    if folder_name not in ALLOWED_FOLDERS[env_value]:
        where = ("Development or Testing" if env_value == "fake" else "Development, Testing or Production")
        code = ("EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY" if env_value == "fake"
                else "EXTERNAL_OPENAI_FOLDER_NOT_ALLOWED")
        return ("STOP: %s. SKARVA_EXTERNAL=%s is set in this window, but this folder (%s) is not %s. Nothing "
                "started. Close this window, open a NEW PowerShell window (the variable will not be set there) and "
                "start Skarva again." % (code, env_value, folder_name, where))
    return None


external_fake_refusal = external_refusal      # name used before 4 Dec


# 4 Dec 2026: settings for SKARVA_EXTERNAL=openai come from the .env file in the environment's own folder.
# Small stdlib reader (no package). It never prints or logs values; only key NAMES appear in messages.
def read_env_file(path):
    """KEY=VALUE lines -> dict. Blank lines and # comments skipped; optional 'export '; one pair of matching
    quotes removed. A missing file gives {}. Values are returned, never printed."""
    values = {}
    try:
        text = open(path, encoding="utf-8-sig").read()
    except FileNotFoundError:
        return values
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.lower().startswith("export "):
            key = key[7:].strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if key:
            values[key] = value
    return values


DEFAULT_OPENAI_MODEL = "gpt-4o-mini"


def openai_settings(env_path):
    """(api_key, model, None) or (None, None, STOP message). The message names the file and the key, never a value."""
    values = read_env_file(env_path)
    key = values.get("OPENAI_API_KEY", "").strip()
    if not key:
        return None, None, ("STOP: OPENAI_API_KEY_MISSING. SKARVA_EXTERNAL=openai needs OPENAI_API_KEY in %s "
                            "(one line: OPENAI_API_KEY=...). Nothing started. Add it with Notepad, save, and start again."
                            % env_path)
    model = values.get("OPENAI_MODEL", "").strip() or DEFAULT_OPENAI_MODEL
    return key, model, None
