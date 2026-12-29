"""Run with: python -m unittest discover tests

Everything happens in temporary folders; the real workspace and ~/.claude are not touched.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from enid import claude_setup, cli


class TempCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.addCleanup(os.chdir, os.getcwd())
        self.addCleanup(cli.set_root, cli.ROOT)

    def patch(self, target, name, value):
        patcher = mock.patch.object(target, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, *args, answers=()):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["enid", *args]), \
                mock.patch("builtins.input", side_effect=list(answers)), \
                contextlib.redirect_stdout(out):
            cli.main()
        return out.getvalue()


class WorkspaceTests(TempCase):
    def setUp(self):
        super().setUp()
        self.patch(cli, "CONFIG_FILE", self.tmp / "home" / "config.json")
        self.patch(cli, "setup_jump_command", lambda: None)
        self.patch(claude_setup, "SAVED_DIR", self.tmp / "none")
        self.root = self.tmp / "drive"
        self.root.mkdir()

    def init(self):
        return self.run_cli("init", str(self.root), "--yes")

    def test_init_creates_folders_and_remembers_root(self):
        self.init()
        for folder in cli.WORKSPACE_FOLDERS:
            self.assertTrue((self.root / folder).is_dir(), folder)
        self.assertEqual(cli.load_root(), self.root)
        self.assertNotIn("Created", self.init())  # second run changes nothing

    def test_init_cancel_changes_nothing(self):
        self.run_cli("init", str(self.root), answers=["n"])
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertFalse(cli.CONFIG_FILE.exists())

    def test_choose_root(self):
        self.assertEqual(cli.choose_root("e"), Path("E:/"))
        self.assertEqual(cli.choose_root("F:\\"), Path("F:/"))
        with mock.patch.dict(os.environ, {"SystemDrive": "C:"}):
            with mock.patch.object(Path, "cwd", return_value=Path("E:/some/folder")):
                self.assertEqual(cli.choose_root(), Path("E:/"))
            with mock.patch.object(Path, "cwd", return_value=Path("C:/Users")):
                with mock.patch.object(Path, "exists", return_value=True):
                    self.assertEqual(cli.choose_root(), Path("D:/"))
                with mock.patch.object(Path, "exists", return_value=False):
                    self.assertEqual(cli.choose_root(), Path("C:/"))

    def test_archive(self):
        self.init()
        active = self.root / "Playground" / "Active"
        (active / "Demo").mkdir()
        os.chdir(active)
        self.run_cli("archive", "Demo\\")
        self.assertTrue((self.root / "Playground" / "Archive" / "Demo").is_dir())
        self.assertIn("Demo", self.run_cli("archive", "list"))

    def test_archive_outside_active_keeps_project(self):
        self.init()
        project = self.root / "Stagging" / "Demo"
        project.mkdir()
        os.chdir(project.parent)
        self.run_cli("archive", "Demo", answers=["y", "y"])
        self.assertTrue(project.is_dir())

    def test_archive_rejects_paths(self):
        self.init()
        os.chdir(self.root / "Playground" / "Active")
        for name in (".", "..", "..\\Archive"):
            self.assertIn("ERROR", self.run_cli("archive", name))


class ClaudeSetupTests(TempCase):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        (self.repo / ".git").mkdir(parents=True)
        self.patch(claude_setup, "REPO_DIR", self.repo)
        self.patch(claude_setup, "SAVED_DIR", self.repo / "claude")
        self.claude_calls = []
        self.patch(claude_setup, "_run_claude", lambda exe, *a: self.claude_calls.append(a) or True)
        self.patch(claude_setup.shutil, "which", lambda name: name)
        self.use_device("old")

        self.write("CLAUDE.md", "my rules")
        self.write("skills/demo/SKILL.md", "demo")
        self.write("skills/demo/.env", "X=1")
        self.write("skills/synced/account/private/SKILL.md", "private")
        self.write("skills/.trash/old/SKILL.md", "private")
        self.write(".credentials.json", "{}")
        self.write("history.jsonl", "{}")
        self.write("settings.json", json.dumps({"hook": str(self.home / "a.js"), "theme": "auto"}))
        self.write("plugins/known_marketplaces.json", json.dumps(
            {"m": {"source": {"source": "git", "url": "https://example.com/m.git"}}}))
        self.write("plugins/installed_plugins.json", json.dumps(
            {"plugins": {"p@m": [{"scope": "user"}], "q@m": [{"scope": "project"}]}}))

    def use_device(self, name):
        self.home = self.tmp / name
        self.base = self.home / ".claude"
        self.base.mkdir(parents=True)
        env = mock.patch.dict(os.environ, {"USERPROFILE": str(self.home), "HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("CLAUDE_CONFIG_DIR", None)

    def write(self, rel, text):
        path = self.base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def saved(self):
        base = self.repo / "claude"
        return {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}

    def test_backup_then_restore_on_new_device(self):
        self.run_cli("claude", "backup")
        self.assertEqual(self.saved(),
                         {"CLAUDE.md", "skills/demo/SKILL.md", "settings.json", "plugins.json"})
        saved_settings = json.loads((self.repo / "claude/settings.json").read_text())
        self.assertEqual(saved_settings["hook"], "{{HOME_WIN}}" + os.sep + "a.js")

        self.use_device("new")
        self.write("CLAUDE.md", "existing")
        self.run_cli("claude", "restore", answers=["y"])
        self.assertEqual((self.base / "CLAUDE.md").read_text(), "my rules")
        self.assertEqual([p.read_text() for p in self.base.glob("backups/*/CLAUDE.md")], ["existing"])
        settings = json.loads((self.base / "settings.json").read_text())
        self.assertEqual(settings["hook"], str(self.home / "a.js"))
        self.assertEqual(self.claude_calls, [
            ("marketplace", "add", "https://example.com/m.git"), ("install", "p@m")])

    def test_backup_stops_on_secret(self):
        self.write("settings.json", json.dumps({"env": {"MY_TOKEN": "abcdef1234567890"}}))
        with self.assertRaises(SystemExit):
            self.run_cli("claude", "backup")
        self.assertEqual(self.saved(), set())

    def test_backup_from_empty_device_asks_first(self):
        self.run_cli("claude", "backup")
        before = self.saved()
        self.use_device("new")
        with self.assertRaises(SystemExit):
            self.run_cli("claude", "backup", answers=["n"])
        self.assertEqual(self.saved(), before)


class SyncTests(ClaudeSetupTests):
    """Uses a real git repo and a local folder as "GitHub"."""

    def setUp(self):
        super().setUp()
        self.remote = self.tmp / "remote.git"
        (self.repo / ".git").rmdir()
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True)
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.remote))
        (self.repo / "code.py").write_text("1")
        self.git("add", "code.py")
        self.git("-c", "user.name=Me", "-c", "user.email=me@example.com", "commit", "-qm", "first")
        self.git("push", "-qu", "origin", "main")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def auto(self):
        return self.run_cli("claude", "sync", "--auto")

    def pushed(self):
        return self.git("ls-tree", "-r", "--name-only", "origin/main").splitlines()

    def test_auto_pushes_only_claude_folder(self):
        (self.repo / "code.py").write_text("unfinished work")
        self.git("add", "code.py")
        self.assertIn("pushed", json.loads(self.auto())["systemMessage"])
        self.assertIn("claude/CLAUDE.md", self.pushed())
        self.assertEqual(self.git("show", "origin/main:code.py"), "1")
        self.assertEqual(self.git("log", "-1", "--format=%ae"), "me@example.com")
        self.assertEqual(self.auto(), "")  # nothing changed

        self.write("CLAUDE.md", "new rules")
        self.auto()
        self.assertEqual(self.git("show", "origin/main:claude/CLAUDE.md"), "new rules")

    def test_auto_stops_on_secret_and_reports_once(self):
        self.write("CLAUDE.md", "ghp_" + "a" * 36)
        self.assertIn("CLAUDE.md:1", self.auto())
        self.assertEqual(self.auto(), "")
        self.assertEqual(self.pushed(), ["code.py"])

    def test_auto_stops_on_removed_file(self):
        self.auto()
        (self.base / "CLAUDE.md").unlink()
        self.assertIn("CLAUDE.md", self.auto())
        self.assertIn("claude/CLAUDE.md", self.pushed())
        self.run_cli("claude", "sync", answers=["y"])
        self.assertNotIn("claude/CLAUDE.md", self.pushed())

    def test_auto_stops_until_other_devices_changes_are_restored(self):
        self.auto()
        (self.repo / "claude" / "CLAUDE.md").write_text("from another device")
        self.git("-c", "user.name=Me", "-c", "user.email=me@example.com", "commit", "-qam", "pull")
        self.git("push", "-q")
        self.assertIn("not restored", self.auto())
        self.run_cli("claude", "restore", "--yes")
        self.assertEqual(self.auto(), "")
        self.assertEqual((self.base / "CLAUDE.md").read_text(), "from another device")

    def test_auto_does_not_push_other_commits(self):
        (self.repo / "code.py").write_text("2")
        self.git("-c", "user.name=Me", "-c", "user.email=me@example.com", "commit", "-qam", "wip")
        self.assertIn("other commits", self.auto())
        self.assertEqual(self.pushed(), ["code.py"])


if __name__ == "__main__":
    unittest.main()
