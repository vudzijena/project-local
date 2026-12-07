"""Outbound guard (4 Dec 2026, David): api.openai.com:443 is allowed ONLY in openai mode; otherwise only Ollama
(127.0.0.1:11434), unchanged. Runs the runner's own restrict_outbound in a subprocess with the real
socket.create_connection replaced by a recorder first, so nothing touches the network."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

REPO = Path(__file__).resolve().parents[2]
PROBE = r'''
import json, runpy, socket, sys
made = []
socket.create_connection = lambda address, *a, **k: made.append(list(address)) or "socket"
g = runpy.run_path(sys.argv[1], run_name="listener_probe")
g["restrict_outbound"]()
results = {}
for host, port in (("127.0.0.1", 11434), ("api.openai.com", 443), ("api.openai.com", 80), ("api.openai.com", 8443),
                   ("API.OPENAI.COM", 443), ("162.159.140.245", 443), ("example.com", 443), ("127.0.0.1", 39273)):
    try:
        socket.create_connection((host, port), timeout=1)
        results["%s:%d" % (host, port)] = "allowed"
    except RuntimeError as error:
        results["%s:%d" % (host, port)] = str(error)
print(json.dumps({"results": results, "made": made, "allowed": [list(a) for a in g["allowed_outbound"]()]}))
'''


def probe(mode):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("SKARVA_EXTERNAL", None)
    if mode:
        env["SKARVA_EXTERNAL"] = mode
    done = subprocess.run([sys.executable, "-c", PROBE, str(REPO / "scripts" / "skarva" / "listener_router.py")],
                          env=env, capture_output=True, text=True, timeout=60, cwd=str(REPO))
    if done.returncode != 0:
        raise AssertionError(done.stderr[-2000:])
    return json.loads(done.stdout.strip().splitlines()[-1])


class OutboundGuardTests(unittest.TestCase):
    def test_openai_mode_allows_api_openai_com_443_and_ollama_only(self):
        out = probe("openai")
        self.assertEqual(out["allowed"], [["127.0.0.1", 11434], ["api.openai.com", 443]])
        allowed = sorted(k for k, v in out["results"].items() if v == "allowed")
        self.assertEqual(allowed, ["127.0.0.1:11434", "api.openai.com:443"])
        self.assertTrue(all(v == "OUTBOUND_FORBIDDEN" for k, v in out["results"].items() if k not in allowed))
        self.assertEqual(out["made"], [["127.0.0.1", 11434], ["api.openai.com", 443]])

    def test_other_modes_allow_ollama_only(self):
        for mode in (None, "fake"):
            with self.subTest(mode=mode):
                out = probe(mode)
                self.assertEqual(out["allowed"], [["127.0.0.1", 11434]])
                self.assertEqual(out["results"]["api.openai.com:443"], "OUTBOUND_FORBIDDEN")
                self.assertEqual(out["made"], [["127.0.0.1", 11434]])


if __name__ == "__main__":
    unittest.main()
