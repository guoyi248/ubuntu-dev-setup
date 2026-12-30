import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import setup
from extras import backup, data, desktop, locale_code


class PlanTest(unittest.TestCase):
    def test_read_only_by_default(self):
        with (
            patch.object(sys, "argv", ["setup.py"]),
            patch.object(subprocess, "run") as run,
        ):
            with patch("builtins.print"):
                setup.main()
            run.assert_not_called()

    @patch("setup.find_ide", return_value=None)
    def test_new_desktop(self, _):
        commands = list(setup.tasks(setup.DEFAULT, []))
        snaps = [c[3] for c in commands if c[:3] == ["sudo", "snap", "install"]]
        self.assertEqual(snaps, ["code", "intellij-idea", "pycharm"])
        self.assertIn("openjdk-21-jdk", commands[1])
        self.assertNotIn("docker.io", commands[1])
        self.assertFalse(any("power" in c for c in commands))
        self.assertTrue(
            any("redhat.java" in c and "ms-python.python" in c for c in commands)
        )

    @patch("setup.find_ide", side_effect=lambda name: "/opt/" + name)
    def test_existing_editors(self, _):
        commands = list(setup.tasks(["idea", "pycharm", "code", "plugins"], []))
        self.assertFalse(any(c[0] == "sudo" for c in commands))
        self.assertIn("MavenRunHelper", commands[-2])
        self.assertNotIn("MavenRunHelper", commands[-1])

    def test_preserve_shortcuts(self):
        with patch(
            "extras.desktop.get",
            side_effect=["['/existing/']", "'<Primary><Shift>Escape'"],
        ):
            self.assertEqual(len(list(desktop.desktop())), 1)

    def test_snapshot_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp)
            values = {("schema", "key"): "original"}
            with (
                patch.object(desktop, "STATE", state),
                patch.object(
                    desktop, "desktop", return_value=[("schema", "key", "new")]
                ),
                patch.object(desktop, "get", side_effect=lambda s, k: values[s, k]),
                patch.object(
                    desktop,
                    "set_value",
                    side_effect=lambda s, k, v: values.update({(s, k): v}),
                ),
            ):
                desktop.main("desktop", False)
                desktop.main("desktop", False)
                self.assertEqual(values["schema", "key"], "new")
                desktop.main("desktop", True)
                self.assertEqual(values["schema", "key"], "original")


class LocalTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name) / "home"
        self.home.mkdir()
        self.root = Path(work.name) / "disk"

    def test_no_config_overwrite(self):
        path = self.home / ".vscode/argv.json"
        locale_code.configure(self.home)
        self.assertEqual(json.loads(path.read_text())["locale"], "zh-cn")
        path.write_text("// my flags")
        locale_code.configure(self.home)
        self.assertEqual(path.read_text(), "// my flags")

    def test_link_and_repeat(self):
        data.apply(data.plan(self.home, self.root, ["codex", "claude"]))
        self.assertTrue((self.home / ".codex/sessions").is_symlink())
        self.assertEqual(data.plan(self.home, self.root, ["codex", "claude"]), {})

    def test_fail_before_changes(self):
        path = self.home / ".config/QQ"
        path.parent.mkdir()
        path.write_text("keep")
        with self.assertRaises(ValueError):
            data.plan(self.home, self.root, ["codex", "qq"])
        self.assertFalse(self.root.exists())
        self.assertEqual(path.read_text(), "keep")

    def test_no_follow(self):
        (self.home / ".config").symlink_to(self.home)
        with self.assertRaises(ValueError):
            data.plan(self.home, self.root, ["qq"])

    def test_backup_scope_and_retention(self):
        data.apply(data.plan(self.home, self.root, ["codex", "claude"]))
        src = self.home / ".codex/sessions"
        (src / "example.jsonl").write_text("{}")
        (src / "auth.json").write_text("excluded")
        (src / "link.jsonl").symlink_to(src / "auth.json")
        (self.home / ".claude/projects/test.jsonl").write_text("{}")
        with patch("builtins.print"):
            for _ in range(9):
                backup.backup(self.home)
        archives = list(self.home.rglob("chat-*.tar.gz"))
        self.assertEqual(len(archives), 7)
        with tarfile.open(archives[0]) as f:
            self.assertEqual(
                set(f.getnames()),
                {".codex/sessions/example.jsonl", ".claude/projects/test.jsonl"},
            )

    def test_no_backup_when_disk_missing(self):
        (self.home / ".claude").mkdir()
        (self.home / ".claude/projects").symlink_to(self.root)
        with self.assertRaises(RuntimeError):
            backup.backup(self.home)


if __name__ == "__main__":
    unittest.main()
