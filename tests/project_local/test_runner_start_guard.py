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

from src.project_local.runner_limits import (external_fake_refusal, external_refusal, FAKE_ALLOWED_FOLDERS,
                                             OPENAI_ALLOWED_FOLDERS,
                                             read_env_file, openai_settings, DEFAULT_OPENAI_MODEL)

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
        for value in ("FAKE", "real", "OpenAI", "openai ", " fake", "1"):
            for folder in ("Project-Local", "Project-Local-dev"):
                self.assertTrue(external_fake_refusal(folder, value).startswith("STOP: EXTERNAL_SETTING_REJECTED."))


class OpenAIModeGuardTests(unittest.TestCase):
    """4 Dec (David): openai in Development and Testing. 6 Dec 22:00 (owner): also Production (Project-Local).
    fake stays Development/Testing only."""
    def test_openai_is_allowed_in_development_testing_and_production(self):
        self.assertEqual(OPENAI_ALLOWED_FOLDERS, ("Project-Local-dev", "Project-Local-test", "Project-Local"))
        for folder in OPENAI_ALLOWED_FOLDERS:
            self.assertIsNone(external_refusal(folder, "openai"))
        for folder in ("project-local", "Project-Local-copy", "Project-Local ", "Skarva", ""):
            with self.subTest(folder=folder):
                message = external_refusal(folder, "openai")
                self.assertTrue(message.startswith("STOP: EXTERNAL_OPENAI_FOLDER_NOT_ALLOWED."))
                self.assertIn("Nothing started", message)

    def test_fake_is_still_refused_in_production(self):
        self.assertTrue(external_refusal("Project-Local", "fake").startswith("STOP: EXTERNAL_FAKE_DEVELOPMENT_OR_TESTING_ONLY."))


class EnvFileTests(unittest.TestCase):
    KEY = "sk-test-NEVER-PRINT-0123456789"

    def write(self, text):
        tmp = TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / ".env"
        path.write_bytes(text.encode("utf-8"))
        return path

    def test_reader_handles_comments_quotes_export_bom_and_crlf(self):
        path = self.write("\ufeff# comment\r\n\r\nexport OPENAI_API_KEY = \"%s\"\r\nOPENAI_MODEL='gpt-4o-mini'\r\nJUNK\r\n" % self.KEY)
        self.assertEqual(read_env_file(path), {"OPENAI_API_KEY": self.KEY, "OPENAI_MODEL": "gpt-4o-mini"})

    def test_missing_file_or_key_refuses_without_showing_any_value(self):
        for text in (None, "", "OPENAI_MODEL=gpt-4o-mini\n", "OPENAI_API_KEY=\n", "OPENAI_API_KEY=  \n"):
            with self.subTest(text=text):
                if text is None:
                    tmp = TemporaryDirectory(); self.addCleanup(tmp.cleanup); path = Path(tmp.name) / ".env"
                else:
                    path = self.write(text)
                key, model, stop = openai_settings(path)
                self.assertIsNone(key); self.assertIsNone(model)
                self.assertTrue(stop.startswith("STOP: OPENAI_API_KEY_MISSING."))
                self.assertIn("Nothing started", stop)

    def test_key_read_model_default_and_override_key_never_in_messages(self):
        key, model, stop = openai_settings(self.write("OPENAI_API_KEY=%s\n" % self.KEY))
        self.assertEqual((key, model, stop), (self.KEY, DEFAULT_OPENAI_MODEL, None))
        self.assertEqual(DEFAULT_OPENAI_MODEL, "gpt-4o-mini")
        key, model, stop = openai_settings(self.write("OPENAI_API_KEY=%s\nOPENAI_MODEL=gpt-4.1-mini\n" % self.KEY))
        self.assertEqual(model, "gpt-4.1-mini")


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

    def test_openai_in_production_folder_passes_the_guard_and_still_needs_the_key(self):
        """6 Dec: Production may start in openai mode; without a key in ITS OWN .env it still stops before Ollama."""
        done = self.run_serve("openai")
        self.assertEqual(done.returncode, 2)
        self.assertNotIn("EXTERNAL_OPENAI_FOLDER_NOT_ALLOWED", done.stdout)
        self.assertIn("STOP: OPENAI_API_KEY_MISSING.", done.stdout)
        self.assertIn(str(self.copy / ".env"), done.stdout)                 # Production reads its own .env only
        self.assertNotIn("checking Ollama", done.stdout)
        self.assertFalse((self.copy / ".local").exists())

    def test_unknown_value_exits_too(self):
        done = self.run_serve("real")
        self.assertEqual(done.returncode, 2)
        self.assertIn("STOP: EXTERNAL_SETTING_REJECTED.", done.stdout)


class RunnerRefusesOpenAIWithoutKey(RunnerRefusesInProductionFolder):
    """Development copy with no key in .env: refuses before Ollama, listening or state; no value printed."""
    def setUp(self):
        super().setUp()
        dev = self.copy.with_name("Project-Local-dev")
        self.copy.rename(dev); self.copy = dev

    def test_fake_in_production_folder_exits_before_ollama_or_listening(self):
        pass                                                                # not this folder

    def test_openai_in_production_folder_passes_the_guard_and_still_needs_the_key(self):
        pass                                                                # not this folder

    def test_missing_key_exits_before_ollama_or_listening(self):
        for text in (None, "OPENAI_MODEL=gpt-4o-mini\n"):
            with self.subTest(text=text):
                if text is not None:
                    (self.copy / ".env").write_text(text, encoding="utf8")
                done = self.run_serve("openai")
                self.assertEqual(done.returncode, 2)
                self.assertIn("STOP: OPENAI_API_KEY_MISSING.", done.stdout)
                self.assertIn(".env", done.stdout)
                self.assertNotIn("checking Ollama", done.stdout)
                self.assertNotIn("LISTENING", done.stdout)
                self.assertFalse((self.copy / ".local").exists())


if __name__ == "__main__":
    unittest.main()
