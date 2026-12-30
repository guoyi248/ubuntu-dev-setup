import hashlib
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import setup
from extras import apps, menu, portainer, shortcuts


class MenuTests(unittest.TestCase):
    def test_all_choices_are_wired(self):
        self.assertEqual(len(menu.KEYS), 50)
        self.assertEqual(menu.parse_choices("1-50"), list(menu.KEYS))
        self.assertEqual(menu.parse_choices("d"), setup.resolve(setup.DEFAULT))
        supported = (
            set(setup.PACKAGES)
            | set(apps.APPS)
            | set(setup.IDE)
            | {"plugins", "backup", "codex", "redisinsight", "firefox"}
        )
        self.assertEqual(supported, set(menu.KEYS))

    def test_documentation_matches_numbers(self):
        readme = (setup.HERE / "README.md").read_text()
        for index, (key, label) in enumerate(menu.LABELS.items(), 1):
            self.assertRegex(
                readme, rf"(?m)^\| {index:02d} \| [^|]*\| .* · `{key}` \|$"
            )

    def test_ranges_and_duplicates(self):
        self.assertEqual(
            menu.parse_choices("07-09, 7 08 java 12-14 17"),
            ["base", "java", "python", "code", "idea", "pycharm", "portainer"],
        )
        for bad in ("0-8", "17-3", "51", "bad", "a;id"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                menu.parse_choices(bad)

    def test_depend_on_docker_one_way(self):
        self.assertEqual(setup.resolve(["docker"]), ["docker"])
        self.assertEqual(setup.resolve(["portainer"]), ["docker", "portainer"])
        self.assertEqual(
            setup.resolve(["docker", "portainer", "docker"]), ["docker", "portainer"]
        )

    def test_dev_only_no_container_or_editor(self):
        commands = list(setup.tasks(["java"], []))
        self.assertEqual(commands[-1][5:], ["openjdk-21-jdk", "maven"])
        self.assertNotIn("portainer", setup.resolve(menu.parse_choices("d")))

    def test_clean_docker_order(self):
        with (
            patch("setup.shutil.which", return_value=None),
            patch("pathlib.Path.exists", return_value=False),
        ):
            commands = list(setup.tasks(["portainer"], []))
        for name in ["docker.io", "docker-compose-v2", "docker-buildx"]:
            self.assertIn(name, commands[1])
        self.assertEqual(
            commands[-2], ["sudo", "systemctl", "enable", "--now", "docker"]
        )
        self.assertTrue(commands[-1][1].endswith("/portainer.py"))

    def test_existing_docker(self):
        with patch("setup.shutil.which", return_value="/usr/bin/docker"):
            commands = list(setup.tasks(["portainer"], []))
        self.assertNotIn("docker.io", commands[1])
        self.assertTrue(commands[-1][1].endswith("/portainer.py"))

    def test_steam_uses_i386_first(self):
        with patch("pathlib.Path.exists", return_value=False):
            commands = list(setup.tasks(["steam"], []))
        self.assertEqual(commands[0], ["sudo", "dpkg", "--add-architecture", "i386"])
        self.assertIn("steam-installer", commands[2])

    def test_local_file_must_match(self):
        app = replace(
            apps.APPS["wps"], sha256=hashlib.sha256(b"test").hexdigest(), size=4
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
            patch("sys.stdin.isatty", return_value=False),
        ):
            folder = Path(tmp) / "Downloads"
            folder.mkdir()
            dest = Path(tmp) / "output.deb"
            f = folder / "wps-office-test.deb"
            f.write_bytes(b"fake")
            self.assertFalse(apps.use_local(app, dest))
            self.assertFalse(dest.exists())
            f.write_bytes(b"test")
            self.assertTrue(apps.use_local(app, dest))
            self.assertEqual(dest.read_bytes(), b"test")

    def test_history_is_opt_in_and_repeatable(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
            patch.object(shortcuts, "BASE", Path(tmp) / "state"),
        ):
            rc = Path(tmp) / ".bashrc"
            rc.write_text("export EDITOR=vim")
            shortcuts.install("history")
            shortcuts.install("history")
            self.assertEqual(rc.read_text().count(shortcuts.BASH_LINE), 1)
            self.assertEqual(
                (shortcuts.BASE / "bashrc.before-history").read_text(),
                "export EDITOR=vim",
            )


class PortainerTests(unittest.TestCase):
    def test_no_reuse_of_existing_container_or_volume(self):
        for listing, volumes in [
            ("portainer other exited []", ""),
            ("demo portainer/portainer-ce:2.45.6 running []", ""),
            ("", "one\nportainer_data"),
        ]:
            with (
                self.subTest(listing=listing),
                patch.object(
                    portainer, "query", side_effect=["29.1.0", listing, volumes]
                ),
                patch("subprocess.run") as run,
                patch.object(portainer, "launch_entry") as entry,
            ):
                portainer.install()
                run.assert_not_called()
                entry.assert_not_called()

    def test_local_socket_only(self):
        with (
            patch.object(portainer, "query", side_effect=["28.2.0", "", ""]),
            patch.object(portainer, "check_port"),
            patch("subprocess.run") as run,
            patch.object(portainer, "launch_entry") as entry,
        ):
            portainer.install()
            command = run.call_args.args[0]
            self.assertIn("unix:///var/run/docker.sock", command)
            self.assertEqual(
                command[command.index("--publish") + 1], "127.0.0.1:9443:9443"
            )
            self.assertEqual(command.count("--publish"), 1)
            self.assertNotIn("--privileged", command)
            entry.assert_called_once()

    def test_old_docker_refused(self):
        with (
            patch.object(portainer, "query", return_value="27.5.0"),
            self.assertRaises(SystemExit),
        ):
            portainer.install()

    def test_existing_managed_instance(self):
        listing = "portainer portainer/portainer-ce:lts running [1]"
        with (
            patch.object(portainer, "query", side_effect=["29.0.0", listing]),
            patch.object(portainer, "launch_entry") as entry,
            patch("subprocess.run") as run,
        ):
            portainer.install()
            entry.assert_called_once()
            run.assert_not_called()

    def test_existing_shortcut_is_preserved(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
        ):
            portainer.launch_entry()
            file = Path(tmp) / ".local/share/applications/ubuntu-dev-portainer.desktop"
            self.assertIn("127.0.0.1:9443", file.read_text())
            file.write_text("local change")
            portainer.launch_entry()
            self.assertEqual(file.read_text(), "local change")
