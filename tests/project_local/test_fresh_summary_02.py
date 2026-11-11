"""Fresh profile fake-only checks; approvals/authorizations SIMULATED."""
from contextlib import redirect_stdout
from dataclasses import FrozenInstanceError,replace
from datetime import datetime,timedelta,timezone
from io import StringIO
import json
from pathlib import Path
from unittest.mock import patch
from src.project_local import summary_release as s,summary_task as t,integrated_model as m,owner_summary_02 as launcher
from src.project_local.app import Blocked,SOURCE,SOURCE_SHA256
from test_summary_release import SummaryFixture,FakeExchange,ORIGINAL_EXCHANGE
from test_version_diagnostic import Connection,Response

class FreshSummaryTests(SummaryFixture):
    def setUp(self):
        super().setUp()
        self.paths=s.Paths(self.paths.root,s.FRESH_PROFILE)
        self.release=s.Release(self.paths,transport=self.fake)
        self.socket_guard=self.enterContext(patch('socket.socket',side_effect=AssertionError('REAL SOCKET FORBIDDEN')))
        self.addCleanup(self.socket_guard.assert_not_called)
    def authorize(self):
        self.paths.releases.mkdir(parents=True,exist_ok=False)
        record=launcher.authorization(self.paths,datetime.now(timezone.utc))
        record['authority']='SIMULATED AUTHOR TEST ONLY'
        self.paths.claim('authorization').write_text(json.dumps(record))
        return record
    def service(self):return t.SummaryService(self.paths,self.release)
    def test_profile_immutable_registered_and_legacy_defaults_preserved(self):
        self.assertEqual(s.Paths().profile,s.LEGACY_PROFILE)
        self.assertEqual(s.Paths().root,s.BASE)
        self.assertEqual(s.TASK_ID,'f7152fd8-bbf9-43e5-9e17-7ed47c835bac')
        with self.assertRaises(FrozenInstanceError):s.FRESH_PROFILE.task_id='x'
        with self.assertRaises(Blocked):s.Paths(self.paths.root,replace(s.FRESH_PROFILE,task_id='x'))
        self.assertEqual(s.Paths(profile=s.FRESH_PROFILE).root,s.BASE/'meeting-live-20261110-02')
        with self.assertRaises(Blocked):s.Paths(s.FRESH_PROFILE.root)
    def test_draft_review_explicit_approval_reopen_exact_reuse_and_profile_isolation(self):
        self.authorize();draft,status=self.service().run('alice','request')
        task=self.paths.profile.task_id
        self.assertEqual((draft['id'],draft['approved'],draft['status']),(task,False,'draft'))
        self.assertEqual(status['provenance']['transport']['release_id'],s.FRESH_PROFILE.release_id)
        with self.assertRaises(Blocked):self.service().run('alice','request')
        reviewed,_=self.service().run('alice','review',task)
        self.service().run('alice','approve',task,source_sha=reviewed['source_sha256'],artifact_sha=reviewed['artifact_sha256'],expires=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(),confirmation='I reviewed and approve these exact bytes')
        again,_=t.SummaryService(self.paths).run('alice','request')
        self.assertEqual(again['artifact'],reviewed['draft']);self.assertEqual(len(self.fake.calls),3)
        with self.assertRaises(Blocked):t.SummaryService(s.Paths(self.paths.root)).saved('alice')
        self.service().run('alice','revoke',task)
        with self.assertRaises(Blocked):self.service().run('alice','request')
        self.assertEqual(len(self.fake.calls),3)
    def test_no_startup_selection_default_launcher_or_denied_calls(self):
        with patch.object(launcher,'offline_checks') as check,redirect_stdout(StringIO()):self.assertEqual(launcher.main([]),1)
        check.assert_not_called()
        model=m.IntegratedModel(m.IntegratedBackend(self.paths,release=self.release))
        model.select_task(m.MEETING);model.select('bob')
        with self.assertRaises(Blocked):model.request()
        self.assertFalse(self.fake.calls);self.assertFalse(self.paths.summary.exists());self.assertFalse(self.paths.csv.exists())
    def test_authorization_cross_profile_collision_and_quotas(self):
        auth=self.authorize();auth['release_id']=s.RELEASE_ID
        self.paths.claim('authorization').write_text(json.dumps(auth))
        with self.assertRaises(Blocked):self.release.validate('alice')
        auth['release_id']=s.FRESH_PROFILE.release_id;self.paths.claim('authorization').write_text(json.dumps(auth))
        folder=self.paths.releases/(s.FRESH_PROFILE.prefix+'.http-evidence');folder.mkdir()
        with self.assertRaises(Blocked):self.release.validate('alice')
        self.assertFalse(self.fake.calls)
        for method,route in [('GET','/api/ps'),('POST','/api/generate')]:
            with self.assertRaises(Blocked):self.release.exchange(method,route)
    def test_version_non200_body_and_sanitized_connect_failure_retained(self):
        self.authorize();self.paths.summary.mkdir()
        conn=Connection(Response(b'bounded error',status=503))
        self.release.transport=ORIGINAL_EXCHANGE
        with patch('http.client.HTTPConnection',return_value=conn) as factory:
            with self.assertRaises(Exception):self.release.generate('alice',SOURCE.read_bytes().decode("utf8"))
        factory.assert_called_once()
        folder=self.paths.releases/(s.FRESH_PROFILE.prefix+'.http-evidence')
        self.assertEqual((folder/'version.bin').read_bytes(),b'bounded error')
        self.assertEqual(json.loads((folder/'version.transport.json').read_text())['http_status'],503)
        self.assertLessEqual((folder/'version.exception.json').stat().st_size,8192)
        self.assertEqual(self.release.calls['generation_post'],0)
        with self.assertRaises(Blocked):self.release.validate('alice')
    def test_pre_response_failure_chain_captured_and_release_closed(self):
        self.authorize();self.paths.summary.mkdir();err=PermissionError(13,'PRIVATE DO NOT KEEP');err.winerror=10013
        self.release.transport=ORIGINAL_EXCHANGE
        with patch('http.client.HTTPConnection',return_value=Connection(error=err)):
            with self.assertRaises(PermissionError):self.release.generate('alice',SOURCE.read_bytes().decode("utf8"))
        folder=self.paths.releases/(s.FRESH_PROFILE.prefix+'.http-evidence')
        raw=(folder/'version.exception.json').read_text();self.assertNotIn('PRIVATE DO NOT KEEP',raw)
        data=json.loads(raw);self.assertEqual(data['phase'],'connect');self.assertEqual(data['exception']['nodes'][0]['winerror'],10013)
        self.assertEqual(json.loads(self.paths.claim('closed').read_text())['status'],'unresolved')
        self.assertEqual(self.release.calls['generation_post'],0)
    def test_fixed_payload_limits_draft_and_generation_capture(self):
        self.authorize();result,_=self.service().run('alice','request')
        self.assertFalse(result['approved']);self.assertEqual([c[3] for c in self.fake.calls],[10,10,1200])
        self.assertEqual(s.sha(json.dumps(self.fake.calls[-1][2]).encode()),s.PAYLOAD_SHA)
        self.assertEqual(self.release.calls,dict(version_get=1,tags_get=1,generation_post=1,generation_admissions=1))
        folder=self.paths.summary/'response-evidence'
        self.assertTrue((folder/'response.bin').exists());self.assertIn('thinking',json.loads((folder/'fields.json').read_text()))
        self.assertFalse(json.loads((folder/'validation-DRAFT_VALIDATED.json').read_text())['approved'])

    def test_fresh_approval_expiry_tamper_and_selection_invalidation(self):
        self.authorize();model=m.IntegratedModel(m.IntegratedBackend(self.paths,release=self.release));model.select_task(m.MEETING);model.select('alice');model.request()
        task=self.paths.profile.task_id
        review,_=self.service().run('alice','review',task)
        self.service().run('alice','approve',task,source_sha=review['source_sha256'],artifact_sha=review['artifact_sha256'],expires=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(),confirmation='I reviewed and approve these exact bytes')
        app=t.SummaryApp(self.paths)
        approval=json.loads(app.row('alice',task)['approval']);approval['expires']='2000-01-01T00:00:00+00:00'
        app.db.execute('UPDATE requests SET approval=?',(json.dumps(approval),));app.db.commit();app.close()
        with self.assertRaises(Blocked):self.service().run('alice','request')
        self.assertEqual(len(self.fake.calls),3)
        model.select_task(m.CSV);self.assertIsNone(model.selected)
    def test_generation_failure_retains_sanitized_exception_and_no_draft(self):
        self.authorize();self.fake.error=PermissionError(13,'SECRET NOT RETAINED')
        with self.assertRaises(Blocked):self.service().run('alice','request')
        folder=self.paths.releases/(s.FRESH_PROFILE.prefix+'.http-evidence')
        failure=(folder/'generation.failure.json').read_text();self.assertNotIn('SECRET NOT RETAINED',failure)
        self.assertEqual(json.loads(failure)['exception']['nodes'][0]['errno'],13)
        self.assertEqual((self.paths.summary/'response-evidence/response.bin').read_bytes(),b'{"partial":')
        self.assertFalse(list(self.paths.summary.glob('*.v1.md')))
        with self.assertRaises(Blocked):self.service().run('alice','request')
        self.assertEqual(len(self.fake.calls),3)

    def test_unreleased_fresh_backend_and_legacy_capability_block_without_state(self):
        with self.assertRaisesRegex(Blocked,'unreleased'):s.Release(s.Paths(self.paths.root)).validate('alice')
        model=m.IntegratedModel(m.IntegratedBackend(self.paths));model.select_task(m.MEETING)
        with self.assertRaisesRegex(Blocked,'unreleased'):model.request()
        self.assertFalse(self.paths.summary.exists());self.assertFalse(self.fake.calls)

    def test_owner_authorization_thirty_minutes_exact_profile(self):
        now=datetime.now(timezone.utc);auth=launcher.authorization(self.paths,now)
        self.assertEqual(datetime.fromisoformat(auth['expires'])-now,timedelta(minutes=30))
        self.assertEqual(auth['task_id'],s.FRESH_PROFILE.task_id);self.assertEqual(auth['release_id'],s.FRESH_PROFILE.release_id)
        self.assertEqual(auth['context'],s.context(self.paths));self.assertEqual(auth['ceilings'],dict(version_get=1,tags_get=1,generation_post=1))
        self.assertFalse(self.paths.releases.exists())
    def test_fresh_draft_capture_retained_with_no_human_approval(self):
        self.authorize();draft,_=self.service().run('alice','request')
        import uuid
        dest=s.TESTS/'meeting-live-02-preparation-20261110'/('SIMULATED-capture-'+str(uuid.uuid4()));dest.mkdir()
        for base in [self.paths.releases,self.paths.summary/'response-evidence']:
            for file in base.rglob('*'):
                if file.is_file():
                    target=dest/base.name/file.relative_to(base);target.parent.mkdir(parents=True,exist_ok=True)
                    with target.open('xb') as stream:stream.write(file.read_bytes())
        (dest/'SIMULATED.json').write_text(json.dumps({'draft':draft,'approval':'NONE; author fake transport only','calls':self.release.calls}))
