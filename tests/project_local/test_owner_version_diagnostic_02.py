"""SIMULATED owner-launcher preparation checks; real sockets forbidden."""
from contextlib import redirect_stdout
from datetime import datetime,timedelta,timezone
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch,Mock
from src.project_local import owner_version_diagnostic_02 as d,ollama
from src.project_local.app import Blocked
from test_version_diagnostic import Connection

WORK=d.TESTS/'owner-version-launcher-02-20261110'
class OwnerLauncherTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(TemporaryDirectory(prefix='SIMULATED-',dir=WORK))).resolve()
        self.paths=d.DiagnosticPaths(self.root)
        self.guards=[self.enterContext(patch(n,side_effect=AssertionError('REAL SOCKET/HTTP FORBIDDEN'))) for n in ('socket.socket','socket.create_connection','http.client.HTTPConnection')]
        for g in self.guards:self.addCleanup(g.assert_not_called)
    def authorize(self):
        d.write_json(self.paths.file('authorization.json'),dict(diagnostic_id=d.IDENTITY,mode='SIMULATED',endpoint='http://127.0.0.1:11434',method='GET',route='/api/version',call_limit=1,deadline_seconds=10,body_limit=131072,metadata_limit=8192,exception_nodes=4,authority='SIMULATED TEST ONLY',expires=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()))
    def test_default_off_no_state_or_checks(self):
        with patch.object(d,'offline_checks') as check,redirect_stdout(StringIO()):self.assertEqual(d.main([]),1)
        check.assert_not_called();self.assertEqual(list(self.root.iterdir()),[])
    def test_success_single_claim_exact_route_and_repeat_blocks(self):
        self.authorize();c=Connection()
        with patch('http.client.HTTPConnection',return_value=c) as factory:out=d.run('alice',paths=self.paths,exchange=ollama.exchange)
        factory.assert_called_once();self.assertEqual(c.requests[0][0],('GET','/api/version'));self.assertEqual(out['status'],'response_received');self.assertEqual(out['mode'],'SIMULATED')
        with self.assertRaises(Blocked):d.run('alice',paths=self.paths,exchange=ollama.exchange)
        self.assertEqual(self.paths.file('response.bin').read_bytes(),b'{"version":"0.40.4"}')
    def test_refusal_sanitized_no_retry(self):
        self.authorize();e=PermissionError(13,'DO NOT RETAIN');e.winerror=10013;c=Connection(error=e)
        with patch('http.client.HTTPConnection',return_value=c) as factory:out=d.run('alice',paths=self.paths,exchange=ollama.exchange)
        factory.assert_called_once();self.assertEqual(out['error']['nodes'][0]['winerror'],10013);self.assertFalse(out['retry']);self.assertNotIn('DO NOT RETAIN',self.paths.file('exception.json').read_text())
    def test_source_hash_mismatch_blocks_without_state(self):
        with patch.object(d,'EXPECTED_SOURCES',{'src/project_local/ollama.py':'0'*64}):
            with self.assertRaises(Blocked):d.offline_checks()
        self.assertEqual(list(self.root.iterdir()),[])
    def test_existing_or_redirected_destination_blocks(self):
        with patch.object(d,'DiagnosticPaths',return_value=self.paths):
            with self.assertRaises(Blocked):d.offline_checks()
        outside=d.BASE/'not-owner-production'
        with self.assertRaises(Blocked):d.DiagnosticPaths(outside)
    def test_command_creates_exact_thirty_minute_authorization_only_when_enabled(self):
        paths=Mock();records=[]
        with patch.object(d,'offline_checks',return_value=paths),patch.object(d,'write_json',side_effect=lambda path,record:records.append(record)),patch.object(d,'run',return_value={'status':'response_received'}) as run,redirect_stdout(StringIO()):
            self.assertEqual(d.main(['--owner-execute','--confirm','ONE VERSION GET ONLY']),0)
        auth=records[0];self.assertEqual(auth['diagnostic_id'],d.IDENTITY);self.assertEqual(auth['call_limit'],1);self.assertEqual(auth['route'],'/api/version');self.assertEqual(auth['mode'],'LIVE')
        expiry=datetime.fromisoformat(auth['expires']);self.assertLess(abs((expiry-datetime.now(timezone.utc)).total_seconds()-1800),2)
        run.assert_called_once_with('alice',paths=paths,live_enabled=True)
        self.assertEqual(list(self.root.iterdir()),[]) # authorization was an in-memory test value only
