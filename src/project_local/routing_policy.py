"""Owner-edited routing policy (1 Dec 2026, David's task). Fixed code, no AI deciding.

File: state-local/routing-policy.json, edited by the owner by hand. Exactly these four keys, each with one of
three settings:

    {"summary": "local_only", "math": "local_only", "general_question": "ask_first", "research": "ask_first"}

Settings:
- local_only : local route only (governed meeting workflow, calculator, local Qwen, approved research reuse).
               Nothing is offered or sent outside.
- ask_first  : local route first; when it cannot answer, the one-time code offer ("yes <code>") as before.
- external   : the outside AI (fake provider in Development) answers directly, still after the confidential
               marker check, the per-attempt cap and the owner's external allowance. Approved research is still
               reused first.

Safety rules (fixed here, not in the file):
- Missing file, unreadable file, not JSON, duplicate keys, a missing/extra/misspelled key or an unknown setting
  -> local_only for EVERY task. One bad entry makes the whole file broken (no partial use).
- The confidential marker always keeps the request local (see effective()), whatever the file says.
- External lane not running (Production: SKARVA_EXTERNAL not set) -> nothing can be offered or sent.
The file is read again on every request, so an owner edit applies to the next request without a restart.
"""
import json
from pathlib import Path

FILE_NAME = "routing-policy.json"
TASKS = ("summary", "math", "general_question", "research")
LOCAL_ONLY, ASK_FIRST, EXTERNAL = "local_only", "ask_first", "external"
SETTINGS = (LOCAL_ONLY, ASK_FIRST, EXTERNAL)
SIZE_LIMIT = 4096
ALL_LOCAL = {task: LOCAL_ONLY for task in TASKS}
# Behaviour before 1 Dec (no policy file existed). Used only when a RouterBridge is built without a policy
# (older unit tests). The runner always passes load_policy(), so a missing file there means ALL_LOCAL.
LEGACY = {"summary": LOCAL_ONLY, "math": LOCAL_ONLY, "general_question": ASK_FIRST, "research": ASK_FIRST}


def _no_duplicates(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key")
    return dict(pairs)


def parse_policy(data):
    """bytes -> (policy, status). status is 'loaded' or 'broken:<REASON>'. Never raises."""
    if not isinstance(data, bytes) or len(data) > SIZE_LIMIT:
        return dict(ALL_LOCAL), "broken:POLICY_SIZE"
    try:
        value = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_no_duplicates)  # -sig: PowerShell/Notepad BOM
    except Exception:
        return dict(ALL_LOCAL), "broken:POLICY_NOT_JSON"
    if not isinstance(value, dict):
        return dict(ALL_LOCAL), "broken:POLICY_NOT_OBJECT"
    if set(value) != set(TASKS):
        return dict(ALL_LOCAL), "broken:POLICY_KEYS"
    if any(not isinstance(value[t], str) or value[t] not in SETTINGS for t in TASKS):
        return dict(ALL_LOCAL), "broken:POLICY_SETTING"
    return {t: value[t] for t in TASKS}, "loaded"


def load_policy(state):
    """(policy, status) from state/routing-policy.json. status: loaded | missing | broken:<REASON>."""
    path = Path(state) / FILE_NAME
    try:
        if not path.is_file():
            return dict(ALL_LOCAL), "missing"
        return parse_policy(path.read_bytes())
    except OSError:
        return dict(ALL_LOCAL), "broken:POLICY_UNREADABLE"


def effective(policy, task, *, marker, external_running, confidential=False):
    """(setting, why) for one request. Pure. why: policy | confidential-marker | external-lane-off | no-task.

    external + confidential marker -> local_only. ask_first + marker stays ask_first because every offer path
    checks the marker first and refuses (no code, nothing sent; behaviour VERIFIED in Item 7 and research R7),
    so the request is still answered locally only. external with the external lane off -> local_only; ask_first
    with the lane off makes no offer (as in Production today)."""
    if task not in TASKS:
        return LOCAL_ONLY, "no-task"
    if confidential:                         # 2 Dec: Confidential class -> local_only for EVERY task and setting
        return LOCAL_ONLY, "confidential-class"
    setting = (policy or {}).get(task, LOCAL_ONLY)
    if setting not in SETTINGS:
        return LOCAL_ONLY, "policy"
    if marker and setting == EXTERNAL:
        return LOCAL_ONLY, "confidential-marker"
    if not external_running and setting == EXTERNAL:
        return LOCAL_ONLY, "external-lane-off"
    return setting, "policy"
