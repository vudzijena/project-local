"""Bounded synthetic runtime adapter; no real provider capability."""
import json,sys,hashlib,time,os,socket,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime,timezone,timedelta
ROOT=Path(__file__).resolve()
while not (ROOT/'src'/'project_local').is_dir():
    ROOT=ROOT.parent
sys.path.insert(0,str(ROOT))
from src.project_local import meeting_coordinator as c
from src.project_local.anythingllm_bridge import Bridge

STATE=c.STATE
TEXT='SYNTHETIC TEST DATA\nNora approved 240 units.\nIvo sends invitations by 18 November 2026.\nVenue is undecided.\nBooking owner is not specified.\nNext meeting 20 November 2026.\n'
FACTS={'budget':'Nora approved 240 units.','invitations':'Ivo sends invitations by 18 November 2026.','venue':'Venue is undecided.','owner':None,'next_date':'Next meeting 20 November 2026.'}
RUBRIC=[dict(key=k,question=q,allow_unknown=u) for k,q,u in [('budget','What budget was approved?',False),('invitations','Who sends invitations and when?',False),('venue','What is the venue decision?',False),('owner','Who books the venue?',True),('next_date','When is the next meeting?',False)]]

def write(name,value):
    p=STATE/name;tmp=p.with_suffix('.tmp')
    with tmp.open('w',encoding='utf8') as f:json.dump(value,f);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def read(name,default):
    p=STATE/name
    return json.loads(p.read_text()) if p.exists() else default
class Counter:
    simulated=True
    identity=c.POLICY['counter_id']
    def __call__(self,prompt):return 1700 # SIMULATED instrumentation, not model count.
class Fake:
    simulated=True
    def __call__(self,method,route,payload,**options):
        count=read('fake-count.json',0)
        if count>=1: c.fail('FAKE_CALL_CEILING')
        if (method,route)!=('POST','/api/generate') or c.canonical({'rubric':RUBRIC,'SOURCE':TEXT}) not in payload['prompt']:c.fail('FAKE_INPUT_REJECTED')
        write('fake-count.json',count+1)
        return {'model':c.MODEL,'done':True,'response':json.dumps(FACTS)}, {'measurement':'SIMULATED'}

def coordinator():return c.Coordinator(STATE,exchange=Fake(),counter=Counter())
def control(action,args):
    app=coordinator();now=datetime.now(timezone.utc)
    if action=='bootstrap':
        STATE.mkdir(parents=True,exist_ok=True)
        if (STATE/'principal.json').exists():raise SystemExit('STOP: bootstrap consumed')
        app.register('alice','planning',1,lambda:TEXT.encode(),RUBRIC,synthetic_confirmation='Reviewed synthetic non-confidential input')
        # Current owner released this existing reviewed workflow and ONE fake call.
        # This records that execution authority, never approval of its future result.
        app.approve_workflow('alice',c.WORKFLOW_SHA,(now+timedelta(hours=2)).isoformat(),'I reviewed and approve this workflow')
        intent=app.intent_review('alice','planning',1)
        app.authorize('alice',intent['request_id'],'planning',1,(now+timedelta(minutes=29)).isoformat(),'Authorize one SIMULATED extraction')
        write('principal.json','bob');write('fake-count.json',0)
        write('execution-authority.json',{'source':'Owner outcome-directed one-meeting release relayed MASTER 2026-11-13','workflow_sha256':c.WORKFLOW_SHA,'mode':'SIMULATED','result_approval':'NONE'})
        return intent
    if action=='allow-alice':
        if read('principal.json',None)!='bob':raise SystemExit('STOP: principal switch consumed')
        write('principal.json','alice');return {'principal':'alice','trust':'single trusted operator configuration; not message authority'}
    if action=='review':return app.review('alice',c.intent_identity('alice','planning',1))
    if action=='approve':
        # Only invoked after a separate actual human exact-byte approval is received.
        if len(args)!=4:raise SystemExit('exact artifact/source/context hashes and future expiry required')
        artifact,source,context,expiry=args
        return app.approve('alice',c.intent_identity('alice','planning',1),artifact_sha=artifact,source_sha=source,context_sha=context,expires=expiry,confirmation=c.CONFIRM_RESULT)
    if action=='stats':
        return {'fake_calls':read('fake-count.json',0),'requests':read('requests.json',[]),'principal':read('principal.json',None)}
    raise SystemExit('CONTROL_ACTION_REJECTED')

class Handler(BaseHTTPRequestHandler):
    response_mode='json'  # Trusted GenericOpenAI nonstreaming configuration.
    def setup(self):super().setup();self.connection.settimeout(10)
    def log_message(self,*args):pass
    def do_GET(self):self.send_error(405)
    def do_POST(self):
        requests=read('requests.json',[])
        if len(requests)>=8:self.send_error(429);return
        # Configuration read is unprotected; permission precedes body and task DB.
        principal=read('principal.json','DENIED')
        app=coordinator();before=read('fake-count.json',0)
        try:
            c.permission(principal)
            if self.path!='/v1/chat/completions':c.fail('CONNECTOR_ROUTE_REJECTED')
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=131072:c.fail('CONNECTOR_BODY_LIMIT')
            body=self.rfile.read(n)
        except c.Blocked:
            # Bridge's first operation repeats permission; no body/task read.
            body=b''
        status,kind,data=Bridge(app,principal=principal,response_mode=self.response_mode).handle('POST',self.path,body)
        requests.append({'principal':principal,'source_reads':app.source_reads,'fake_before':before,'fake_after':read('fake-count.json',0),'response_sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'status':status})
        write('requests.json',requests)
        self.send_response(status);self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)));self.send_header('Connection','close');self.end_headers();self.wfile.write(data)

def serve():
    # No outbound socket use is permitted in this Python process.
    socket.create_connection=lambda *a,**k:(_ for _ in ()).throw(RuntimeError('OUTBOUND_FORBIDDEN'))
    server=HTTPServer(('127.0.0.1',39271),Handler)
    server.serve_forever()
if __name__=='__main__':
    if sys.argv[1:] == ['serve']:serve()
    else:print(json.dumps(control(sys.argv[1],sys.argv[2:]),sort_keys=True))

