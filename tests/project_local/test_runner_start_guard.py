"""Start guard (2 Dec 2026, owner): the runner refuses to start with SKARVA_EXTERNAL=fake unless its folder is
Development (Project-Local-dev) or Testing (Project-Local-test). Same idea as SEED_DEVELOPMENT_OR_TESTING_ONLY.
The subprocess tests use a throwaway copy whose folder is named like Production; the runner must exit before it
checks Ollama, listens on a port or reads any state."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from src.project_local.runner_limits import external_fake_refusal, FAKE_ALLOWED_FOLDERS

REPO = Path(__file__).resolve().parents[2]


class GuardFunctionTests(unittest.TestCase):
    def test_fake_is_allowed_only_in_development_and_testing(self):
        self.assertEqual(FAKE_ALLOWED_FOLDERS, ("Project-Local-dev", "Project-Local-test"))
        for folder in FAKE_ALLOWED_FOLDERS:
            self.assertIsNone(external_fake_refusal(folder, "fake"))
        for folder in ("Project-Local", "project-local-dev", "Project-Local-dev-copy", "Skarva", ""):
            with self.subTest(folder=folder):
                message = external_fake_refusal(folder, "fake")
                self.assertTrue(message.startswith("STOP: EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY."))
                self.assertIn("Nothing started", message)

    def test_unset_variable_starts_anywhere(self):
        for folder in ("Project-Local", "Project-Local-dev"):
            self.assertIsNone(external_fake_refusal(folder, None))
            self.assertIsNone(external_fake_refusal(folder, ""))

    def test_any_other_value_is_refused_everywhere(self):
        for value in ("FAKE", "real", "openai", " fake", "1"):
            for folder in ("Project-Local", "Project-Local-dev"):
                self.assertTrue(external_fake_refusal(folder, value).startswith("STOP: EXTERNAL_SETTING_REJECTED."))


class RunnerRefusesInProductionFolder(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.copy = Path(tmp.name) / "Project-Local"                        # named like Production
        shutil.copytree(REPO / "src", self.copy / "src", ignore=shutil.ignore_patterns("__pycache__"))
        (self.copy / "scripts" / "skarva").mkdir(parents=True)
        shutil.copy(REPO / "scripts" / "skarva" / "listener_router.py", self.copy / "scripts" / "skarva")

    def run_serve(self, value):
        env = dict(os.environ, SKARVA_EXTERNAL=value, SKARVA_PORT="39298", PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(self.copy / "scripts" / "skarva" / "listener_router.py"), "serve"],
                              env=env, capture_output=True, text=True, timeout=60, cwd=str(self.copy))

    def test_fake_in_production_folder_exits_before_ollama_or_listening(self):
        done = self.run_serve("fake")
        self.assertEqual(done.returncode, 2)
        self.assertIn("STOP: EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY.", done.stdout)
        self.assertIn("(Project-Local)", done.stdout)
        self.assertNotIn("checking Ollama", done.stdout)
        self.assertNotIn("LISTENING", done.stdout)
        self.assertFalse((self.copy / ".local").exists())                  # no state folder created or read

    def test_unknown_value_exits_too(self):
        done = self.run_serve("real")
        self.assertEqual(done.returncode, 2)
        self.assertIn("STOP: EXTERNAL_SETTING_REJECTED.", done.stdout)


if __name__ == "__main__":
    unittest.main()
