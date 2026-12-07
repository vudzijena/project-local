"""Host runner for LOCAL-OLLAMA mode WITH the Stage 1 router (router.py). Same as listener_local.py except:
- requests go through RouterBridge (governed lane unchanged; other lanes blocked, no model call)
- decisions are appended to state-local/router-decisions.jsonl (hash + length only); `decisions` command prints them
- port comes from SKARVA_PORT (default 39271)
- request cap: 1000 requests per run of the runner (runner_limits.RunCap), not per lifetime of requests.json
- calculations (e.g. `calc 2+2*3`) are answered by normal code, no AI (ordinary lane)
- general questions go to the open-local lane (local Qwen, UNCHECKED) only under an allowance granted by
  `grant-open <per_hour> <per_day> <expiry>`; `open-calls` prints its call log (no text)
- external lane (Item 7, Development): ONLY when the environment variable SKARVA_EXTERNAL=fake is set in
  the window that starts the runner. It uses an IN-PROCESS fake provider (no socket; restrict_outbound
  unchanged). Owner commands: `grant-external <per_hour> <per_day> <expiry>`, `external-calls` (no text),
  `guard-check` (shows that connections other than 127.0.0.1:11434 raise OUTBOUND_FORBIDDEN).
  Without the variable the external lane stays LANE_NOT_ENABLED_EXTERNAL (Demo default).
  With it, an open-local "I don't know" answer is followed by an escalation offer; `yes <code>` sends
  only the original question to the fake provider (`external:` stays as a test trigger).

- real OpenAI (4 Dec, David): SKARVA_EXTERNAL=openai, Development/Testing, and Production from 6 Dec 22:00 (owner
  decision, AnythingLLM demo); fake stays Development/Testing only (start guard). OPENAI_API_KEY and optional
  OPENAI_MODEL (default gpt-4o-mini) come from the .env file in this environment's folder; a missing key refuses to start.
  At start: ONE GET /v1/models checks the model (the key is never printed). The outbound guard then also allows
  api.openai.com:443, and only in this mode. Same gates as the fake provider; every send needs the owner code.
  stats: external_real_calls and external_tokens (from the API usage field). Logs: hashes, lengths, token counts only.

Original: Synthetic, non-confidential fixture only.

Differences from the earlier SIMULATED runner (listener.py):
- uses the reviewed local Ollama exchange (one bounded POST per authorization), not a fake
- allows outbound sockets to exactly 127.0.0.1:11434 (Ollama); every other outbound socket is refused
- counts model dispatches from the coordinator's own database events, not a fake counter
- keeps its own state folder (state-local), so the earlier SIMULATED evidence is untouched

- research (30 Nov, owner decisions): owner-only commands on state-local/research.sqlite3 (separate file; the
  meeting database is not changed): register-research, approve-research, renew-research, revoke-research,
  review-research, research-records; seed-research-fixtures (Development/Testing only, empty state only).
  "research <topic>" requests go to the research lane: approved fresh records are reused with no AI call in
  every environment; stale/none offers need SKARVA_EXTERNAL=fake, otherwise "Research lane not enabled.
  Nothing sent." See src/project_local/research.py.

- routing policy (1 Dec, David's task): state-local/routing-policy.json, edited by the owner by hand, is read on
  EVERY request (an edit applies to the next request, no restart). Keys summary, math, general_question,
  research; settings local_only | ask_first | external. Missing or broken file = local_only for everything.
  `policy` prints what is in force and why; `stats` shows it too. See src/project_local/routing_policy.py.

Commands:  approve-public-prompt <file> | revoke-public-prompt | policy | preflight | bootstrap | allow-alice | retry <revision> | review | approve <artifact> <source> <context> <expiry> | stats | decisions | grant-open <per_hour> <per_day> <expiry> | open-calls | renew-approvals <expiry> [revision] | revoke <revision> | abandon-stuck <revision> | grant-external <per_hour> <per_day> <expiry> | external-calls | guard-check | register-research <file> | approve-research <id> <artifact_sha256> [review_by] | renew-research <id> [review_by] | revoke-research <id> | review-research <id> | research-records | seed-research-fixtures | serve
"""
import json, sys, hashlib, time, os, socket, sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone, timedelta

os.environ["SKARVA_MEETING_MODE"] = "local-ollama"   # must be set BEFORE importing the coordinator
ROOT = Path(__file__).resolve()
while not (ROOT / 'src' / 'project_local').is_dir():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from src.project_local import meeting_coordinator as c
from src.project_local import meeting_local as ml
from src.project_local.router import RouterBridge, GOVERNED, OPEN_LOCAL, ORDINARY, EXTERNAL, RESEARCH
from src.project_local.external import ExternalLane, FakeProvider
from src.project_local.open_local import OpenLocalLane
from src.project_local.runner_limits import RunCap, external_refusal, openai_settings
from src.project_local.openai_provider import OpenAIProvider, OpenAIError
from src.project_local.anythingllm_bridge import models_list
from src.project_local.confidentiality import Classifier, approve_public_prompt, revoke_public_prompt, load_approved_prompt
from src.project_local.routing_policy import load_policy, FILE_NAME as POLICY_FILE
from src.project_local.runner_commands import renew_approvals, revoke_result, abandon_stuck
from src.project_local.research import (ResearchStore, ResearchLane, register_research, approve_research, renew_research,
                                        revoke_research, review_research, research_records, seed_fixtures)

RESEARCH_COMMANDS = {
    'register-research': ('register-research <file>', 1, 1, register_research),
    'approve-research': ('approve-research <id> <artifact_sha256> [days 1-180 or YYYY-MM-DD; default 90]', 2, 3, approve_research),
    'renew-research': ('renew-research <id> [days 1-180 or YYYY-MM-DD; default 90]', 1, 2, renew_research),
    'revoke-research': ('revoke-research <id>', 1, 1, revoke_research),
    'review-research': ('review-research <id>', 1, 1, review_research),
    'research-records': ('research-records', 0, 0, research_records),
}

STATE = c.STATE
EXTERNAL_MODE = os.environ.get('SKARVA_EXTERNAL') or ''         # '', 'fake' (Dev/Test) or 'openai' (Dev/Test/Production)
EXTERNAL_FAKE = EXTERNAL_MODE == 'fake'                          # off by default
FAKE_PROVIDER = FakeProvider()                                 # in-process; opens no socket
PROVIDER = FAKE_PROVIDER                                       # serve() puts the OpenAI provider here in openai mode
CONFIRM_AUTH = c.POLICY["authorize_confirmation"]
TEXT = 'SYNTHETIC TEST DATA\nNora approved 240 units.\nIvo sends invitations by 18 November 2026.\nVenue is undecided.\nBooking owner is not specified.\nNext meeting 20 November 2026.\n'
RUBRIC = [dict(key=k, question=q, allow_unknown=u) for k, q, u in [
    ('budget', 'What budget was approved?', False), ('invitations', 'Who sends invitations and when?', False),
    ('venue', 'What is the venue decision?', False), ('owner', 'Who books the venue?', True),
    ('next_date', 'When is the next meeting?', False)]]


def write(name, value):
    p = STATE / name
    tmp = p.with_suffix('.tmp')
    with tmp.open('w', encoding='utf8') as f:
        json.dump(value, f); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)


def read(name, default):
    p = STATE / name
    return json.loads(p.read_text()) if p.exists() else default


def dispatches():
    """Authoritative count: coordinator events of kind application_dispatch_boundary."""
    path = STATE / 'coordinator.sqlite3'
    if not path.exists():
        return 0
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    try:
        return db.execute("select count(*) from events where kind='application_dispatch_boundary'").fetchone()[0]
    finally:
        db.close()


def external_tokens():
    """4 Dec: total tokens used by real (OpenAI) answers, summed from the external log's "answer" entries (numbers only)."""
    total = {'prompt_tokens': 0, 'completion_tokens': 0, 'total_tokens': 0}
    for entry in ExternalLane(STATE, provider=FAKE_PROVIDER).calls():
        if entry.get('outcome') == 'ANSWERED':
            for k in total:
                total[k] += int((entry.get('tokens') or {}).get(k, 0))
    return total


def research_counts():
    """Record count per state in research.sqlite3 (read only; {} if the file does not exist yet)."""
    counts = {}
    for record in ResearchStore(STATE).records():
        counts[record['status']] = counts.get(record['status'], 0) + 1
    return counts


def coordinator():
    return c.Coordinator(STATE, exchange=ml.ReviewedOllamaExchange(), counter=ml.Utf8ByteUpperBoundCounter())


def authorize(app, source_id, revision, now):
    intent = app.intent_review('alice', source_id, revision)
    app.authorize('alice', intent['request_id'], source_id, revision, (now + timedelta(minutes=29)).isoformat(), CONFIRM_AUTH)
    return intent


def control(action, args):
    now = datetime.now(timezone.utc)
    if action == 'preflight':
        return ml.preflight()
    if action == 'bootstrap':
        ml.preflight()   # refuse to grant anything if Ollama / model / digest are not as pinned
        STATE.mkdir(parents=True, exist_ok=True)
        if (STATE / 'principal.json').exists():
            raise SystemExit('STOP: bootstrap consumed')
        app = coordinator()
        app.register('alice', 'planning', 1, lambda: TEXT.encode(), RUBRIC, synthetic_confirmation='Reviewed synthetic non-confidential input')
        app.approve_workflow('alice', c.WORKFLOW_SHA, (now + timedelta(hours=2)).isoformat(), 'I reviewed and approve this workflow')
        intent = authorize(app, 'planning', 1, now)
        write('principal.json', 'bob')
        write('execution-authority.json', {'source': 'Owner-run local Ollama baseline', 'workflow_sha256': c.WORKFLOW_SHA,
                                           'mode': c.POLICY['mode'], 'model': c.MODEL, 'model_digest': c.DIGEST,
                                           'result_approval': 'NONE'})
        return intent
    if action == 'allow-alice':
        if read('principal.json', None) != 'bob':
            raise SystemExit('STOP: principal switch consumed')
        write('principal.json', 'alice')
        return {'principal': 'alice', 'trust': 'single trusted operator configuration; not message authority'}
    if action == 'retry':
        # A failed or unresolved attempt is final. A NEW source revision is the only way to try again.
        revision = int(args[0])
        ml.preflight()
        app = coordinator()
        app.register('alice', 'planning', revision, lambda: TEXT.encode(), RUBRIC, synthetic_confirmation='Reviewed synthetic non-confidential input')
        return authorize(app, 'planning', revision, now)
    if action == 'review':
        revision = int(args[0]) if args else 1
        return coordinator().review('alice', c.intent_identity('alice', 'planning', revision))
    if action == 'approve':
        if len(args) not in (4, 5):
            raise SystemExit('artifact/source/context hashes and future expiry required (optional 5th: revision)')
        artifact, source, context, expiry = args[:4]
        revision = int(args[4]) if len(args) == 5 else 1
        return coordinator().approve('alice', c.intent_identity('alice', 'planning', revision), artifact_sha=artifact,
                                     source_sha=source, context_sha=context, expires=expiry, confirmation=c.CONFIRM_RESULT)
    if action == 'renew-approvals':
        # Workflow approval + re-approval of an ALREADY approved result (same bytes); expiry <= 7 days.
        if len(args) not in (1, 2):
            raise SystemExit('renew-approvals <expiry ISO with timezone, at most 7 days ahead> [revision]')
        revision = int(args[1]) if len(args) == 2 else 1
        return renew_approvals(coordinator(), 'alice', args[0], c.intent_identity('alice', 'planning', revision))
    if action == 'revoke':
        # Revoked results are never reused or renewed; only a new revision can produce a new result.
        if len(args) != 1:
            raise SystemExit('revoke <revision>')
        return revoke_result(coordinator(), 'alice', c.intent_identity('alice', 'planning', int(args[0])))
    if action == 'abandon-stuck':
        # Closes an in_flight job left by a stopped runner: unresolved, no artifact, no model call.
        # The same revision stays refused; register a new revision with `retry <n>` to run again.
        if len(args) != 1:
            raise SystemExit('abandon-stuck <revision>')
        return abandon_stuck(coordinator(), 'alice', c.intent_identity('alice', 'planning', int(args[0])))
    if action == 'seed-research-fixtures':
        # Development/Testing only: loads the fictional fixtures into an EMPTY research.sqlite3.
        if ROOT.name not in ('Project-Local-dev', 'Project-Local-test'):
            return {'status': 'refused', 'reason': 'SEED_DEVELOPMENT_OR_TESTING_ONLY', 'changed': False}
        try:
            return seed_fixtures(ResearchStore(STATE), read('principal.json', 'DENIED'), ROOT / 'fixtures' / 'synthetic' / 'research')
        except c.Blocked as error:
            return {'status': 'refused', 'reason': error.code, 'detail': getattr(error, 'detail', '') or error.code, 'changed': False}
    if action in RESEARCH_COMMANDS:
        # Owner-only research commands (research.sqlite3, separate from the meeting database). The actor is the
        # configured principal, checked first; a refusal prints its code and detail, no traceback, no change.
        usage, low, high, run = RESEARCH_COMMANDS[action]
        if not low <= len(args) <= high:
            raise SystemExit(usage)
        try:
            return run(ResearchStore(STATE), read('principal.json', 'DENIED'), *args)
        except c.Blocked as error:
            return {'status': 'refused', 'reason': error.code, 'detail': getattr(error, 'detail', '') or error.code, 'changed': False}
    if action in ('approve-public-prompt', 'revoke-public-prompt'):
        # 2 Dec (A2): owner-only; permission first. Stores only SHA-256 + length of ONE exact prompt (skarva-public only).
        try:
            c.permission(read('principal.json', 'DENIED'))
        except c.Blocked as error:
            return {'status': 'refused', 'reason': error.code, 'changed': False}
        if action == 'approve-public-prompt':
            if len(args) != 1:
                raise SystemExit('approve-public-prompt <file with the exact prompt text>')
            return approve_public_prompt(STATE, args[0])
        if args:
            raise SystemExit('revoke-public-prompt')
        return revoke_public_prompt(STATE)
    if action == 'grant-open':
        if len(args) != 3:
            raise SystemExit('grant-open <per_hour> <per_day> <expiry ISO with timezone>')
        return OpenLocalLane(STATE).grant(*args)
    if action == 'open-calls':
        return OpenLocalLane(STATE).calls()
    if action == 'grant-external':
        if len(args) != 3:
            raise SystemExit('grant-external <per_hour> <per_day> <expiry ISO with timezone>')
        return ExternalLane(STATE, provider=FAKE_PROVIDER).grant(*args)
    if action == 'external-calls':
        return ExternalLane(STATE, provider=FAKE_PROVIDER).calls()
    if action == 'guard-check':
        restrict_outbound()
        results = {}
        checks = (('127.0.0.1', 39271), ('127.0.0.1', 39273), ('127.0.0.1', 8080), ('10.0.0.1', 443), ('93.184.216.34', 80),
                  ('api.openai.com', 80), ('api.openai.com', 8443))
        if EXTERNAL_MODE != 'openai':
            checks += (OPENAI_ADDRESS,)   # forbidden unless this window is in openai mode (then it would really connect)
        for host, port in checks:
            try:
                socket.create_connection((host, port), timeout=2).close()
                results['%s:%d' % (host, port)] = 'CONNECTED (GUARD FAILED)'
            except RuntimeError as error:
                results['%s:%d' % (host, port)] = str(error)
            except OSError as error:
                results['%s:%d' % (host, port)] = 'OSError (guard did not stop it): %s' % error
        return {'allowed_only': ', '.join('%s:%d' % a for a in allowed_outbound()), 'checks': results}
    if action == 'policy':
        policy, status = load_policy(STATE)
        return {'file': str(STATE / POLICY_FILE), 'status': status, 'in_force': policy,
                'external_enabled_in_this_window': bool(EXTERNAL_MODE), 'external_mode_in_this_window': EXTERNAL_MODE or 'off',
                'note': 'Confidential marker keeps any request local. Without SKARVA_EXTERNAL (fake or openai) in the runner window, external acts as local_only. With openai, external acts as ask_first (owner code).'}
    if action == 'decisions':
        p = STATE / 'router-decisions.jsonl'
        return [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()] if p.exists() else []
    if action == 'stats':
        policy, status = load_policy(STATE)
        return {'routing_policy': dict(policy, status=status), 'approved_public_prompt': load_approved_prompt(STATE), 'model_dispatches': dispatches(), 'open_local_calls': sum(1 for x in OpenLocalLane(STATE).calls() if x.get('dispatched')), 'external_fake_calls': ExternalLane(STATE, provider=FAKE_PROVIDER).dispatched('fake'), 'external_real_calls': ExternalLane(STATE, provider=FAKE_PROVIDER).dispatched('openai'), 'external_tokens': external_tokens(), 'external_enabled': bool(EXTERNAL_MODE), 'external_mode_in_this_window': EXTERNAL_MODE or 'off', 'research_records': research_counts(), 'requests': read('requests.json', []), 'principal': read('principal.json', None)}
    raise SystemExit('CONTROL_ACTION_REJECTED')


class Handler(BaseHTTPRequestHandler):
    response_mode = 'json'  # nonstreaming Generic OpenAI configuration
    cap = RunCap(0)         # replaced in serve() with the count stored at start of this run

    def setup(self):
        super().setup(); self.connection.settimeout(10)

    def log_message(self, *args):
        pass

    def do_GET(self):
        # 2 Dec: GET /v1/models lists skarva-v1 (Confidential) and skarva-public (Public). Permission first.
        try:
            c.permission(read('principal.json', 'DENIED'))
            if self.path.split('?')[0] != '/v1/models':
                self.send_error(405); return
            status, data = 200, json.dumps(models_list(), sort_keys=True).encode()
        except c.Blocked:
            status, data = 403, b'{"error": {"code": "PERMISSION_DENIED"}}'
        except Exception:
            status, data = 500, b'{"error": {"code": "MODELS_FAILURE"}}'
        self.send_response(status); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data))); self.send_header('Connection', 'close'); self.end_headers(); self.wfile.write(data)

    def do_POST(self):
        requests = read('requests.json', [])
        if not Handler.cap.allow(len(requests)):
            self.send_error(429); return
        principal = read('principal.json', 'DENIED')
        app = coordinator(); before = dispatches()
        started = time.monotonic()
        try:
            c.permission(principal)
            if self.path != '/v1/chat/completions':
                c.fail('CONNECTOR_ROUTE_REJECTED')
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 < n <= 131072:
                c.fail('CONNECTOR_BODY_LIMIT')
            body = self.rfile.read(n)
        except c.Blocked:
            body = b''   # the bridge repeats the permission check first; no body or task read
        external = ExternalLane(STATE, provider=PROVIDER) if EXTERNAL_MODE else None
        policy, _policy_status = load_policy(STATE)   # read on every request; missing/broken -> all local_only
        status, kind, data = RouterBridge(app, principal=principal, response_mode=self.response_mode, log_path=STATE / 'router-decisions.jsonl',
                                          enabled={GOVERNED, ORDINARY, OPEN_LOCAL, RESEARCH} | ({EXTERNAL} if EXTERNAL_MODE else set()),
                                          open_lane=OpenLocalLane(STATE), external_lane=external,
                                          research_lane=ResearchLane(ResearchStore(STATE), external_lane=external),
                                          policy=policy, classes=Classifier(state=STATE)).handle('POST', self.path, body)
        requests.append({'principal': principal, 'source_reads': app.source_reads, 'dispatches_before': before,
                         'dispatches_after': dispatches(), 'seconds': round(time.monotonic() - started, 1),
                         'response_sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'status': status})
        write('requests.json', requests)
        self.send_response(status); self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(data))); self.send_header('Connection', 'close'); self.end_headers(); self.wfile.write(data)


OLLAMA_ADDRESS = ('127.0.0.1', 11434)
OPENAI_ADDRESS = ('api.openai.com', 443)


def allowed_outbound(mode=None):
    """Addresses the guard lets through. 4 Dec: api.openai.com:443 ONLY in openai mode; otherwise Ollama only."""
    mode = EXTERNAL_MODE if mode is None else mode
    return (OLLAMA_ADDRESS, OPENAI_ADDRESS) if mode == 'openai' else (OLLAMA_ADDRESS,)


def restrict_outbound(mode=None):
    """Process-level guard (not an OS firewall): only the allowed (host, port) pairs may be connected to via
    create_connection. The host is compared as written (a name, not a looked-up address)."""
    real = socket.create_connection
    allowed = allowed_outbound(mode)

    def only_allowed(address, *a, **k):
        if tuple(address) not in allowed:
            raise RuntimeError('OUTBOUND_FORBIDDEN')
        return real(address, *a, **k)
    socket.create_connection = only_allowed


def serve():
    refusal = external_refusal(ROOT.name, os.environ.get('SKARVA_EXTERNAL'))
    if refusal:   # 2 Dec: before Ollama, listening or reading any state
        print(refusal, flush=True)
        sys.exit(2)
    if EXTERNAL_MODE == 'openai':   # 4 Dec: key and model from this folder's .env; the key is never printed
        api_key, model, stop = openai_settings(ROOT / '.env')
        if stop:
            print(stop, flush=True)
            sys.exit(2)
        print('External model (OpenAI): %s  (key read from .env; not shown)' % model, flush=True)
        global PROVIDER
        PROVIDER = OpenAIProvider(api_key, model)
        del api_key
    port = int(os.environ.get('SKARVA_PORT', '39271'))
    print('Skarva starting: checking Ollama and the pinned Qwen model...', flush=True)
    ml.preflight()   # fail early, before listening, if Ollama / model / digest are not as pinned
    print('Model check OK.', flush=True)
    restrict_outbound()
    if EXTERNAL_MODE == 'openai':   # 4 Dec: ONE GET /v1/models, through the outbound guard; no chat call
        try:
            PROVIDER.check_model()
        except OpenAIError as error:
            print('STOP: OPENAI_MODEL_CHECK_FAILED (%s) for model %s. Nothing started. Check OPENAI_MODEL and the key in .env, '
                  'and the internet connection, then start again.' % (error.code, PROVIDER.model), flush=True)
            sys.exit(2)
        print('OpenAI model check OK: %s is available to this key (1 call to /v1/models; no chat call).' % PROVIDER.model, flush=True)
    Handler.cap = RunCap(len(read('requests.json', [])))
    server = HTTPServer(('127.0.0.1', port), Handler)
    print('LISTENING on 127.0.0.1:%d  (state: %s). Leave this window open; Ctrl+C stops Skarva.' % (port, STATE), flush=True)
    print('External lane: %s' % ({'fake': 'ENABLED with in-process FAKE provider (Development)',
                                  'openai': 'ENABLED with REAL OpenAI provider (%s). Every send needs the owner code (yes <code>).'
                                            % PROVIDER.model}.get(EXTERNAL_MODE, 'off')), flush=True)
    policy, status = load_policy(STATE)
    print('Routing policy: %s %s (read again on every request)' % (status, json.dumps(policy, sort_keys=True)), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('Skarva stopped (Ctrl+C).', flush=True)
    finally:
        server.server_close()


if __name__ == '__main__':
    if sys.argv[1:] == ['serve']:
        serve()
    else:
        print(json.dumps(control(sys.argv[1], sys.argv[2:]), sort_keys=True))
