import io
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import go
import setup
from extras import apps, harness, menu


class BootstrapTests(unittest.TestCase):
    def runtime_zip(self, changed=False):
        buffer = io.BytesIO()
        paths = [
            setup.HERE / "setup.py",
            *(setup.HERE / "extras").glob("*.py"),
            *(setup.HERE / "extras").glob("*.bash"),
        ]
        with zipfile.ZipFile(buffer, "w") as archive:
            for path in paths:
                data = path.read_bytes()
                if changed and path.name == "menu.py":
                    data += b"\n# tampered"
                archive.writestr(go.PREFIX + str(path.relative_to(setup.HERE)), data)
            archive.writestr(
                go.PREFIX + "extras/../../unexpected.py", b"never executed"
            )
        return buffer.getvalue()

    def test_runtime_integrity(self):
        files = go.sources(self.runtime_zip())
        self.assertIn("extras/harness.py", files)
        self.assertFalse(any(".." in key for key in files))
        with self.assertRaises(ValueError):
            go.sources(self.runtime_zip(changed=True))

    def test_menu_with_no_git_or_pip_on_path(self):
        with tempfile.TemporaryDirectory() as home:
            for name, contents in go.sources(self.runtime_zip()).items():
                dest = Path(home) / name
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(contents)
            result = subprocess.run(
                ["/usr/bin/python3", "-E", "-s", "setup.py", "--menu", "--apply"],
                cwd=home,
                env={"PATH": home, "HOME": home, "LANG": "C.UTF-8"},
                text=True,
                input="\n",
                capture_output=True,
                check=True,
            )
            self.assertIn("[51] 网易 UU 远程", result.stdout)
            self.assertIn("[52] DeepSeek Harness", result.stdout)
            self.assertIn("已取消", result.stdout)

    def test_launcher_removes_staging_directory(self):
        with (
            patch("go.download", return_value=go.sources(self.runtime_zip())),
            patch.object(sys, "argv", ["go.py", "--preview"]),
            patch("go.os.geteuid", return_value=1000),
            patch("go.subprocess.run") as run,
        ):
            run.return_value.returncode = 0
            self.assertEqual(go.main(), 0)
            self.assertNotIn("--apply", run.call_args.args[0])
            self.assertFalse(Path(run.call_args.kwargs["cwd"]).exists())


class ExtraAppTests(unittest.TestCase):
    def test_no_implicit_remote_service(self):
        self.assertEqual(
            menu.parse_choices("51 52 uu deepseek-harness"), ["uuyc", "deepseek"]
        )
        for text in ("a", "d", "1-50"):
            self.assertTrue({"uuyc", "deepseek"}.isdisjoint(menu.parse_choices(text)))

    def test_mixed_appimage_and_deb(self):
        with (
            patch.object(
                sys, "argv", ["setup.py", "--only", "uuyc", "deepseek", "--apply"]
            ),
            patch("setup.check_host"),
            patch("extras.apps.installed", return_value=False),
            patch(
                "extras.apps.prepare",
                side_effect=lambda app, folder, **kwargs: folder / app.filename,
            ),
            patch("subprocess.run") as run,
            patch("builtins.print") as messages,
        ):
            setup.main()
        self.assertIn("后台服务", str(messages.call_args_list))
        commands = [c.args[0] for c in run.call_args_list]
        apt = commands[1]
        self.assertIn("libfuse2t64", apt)
        self.assertIn("squashfs-tools", apt)
        self.assertTrue(apt[-1].endswith("/uuyc.deb"))
        self.assertNotIn("AppImage", " ".join(apt))
        self.assertTrue(commands[2][1].endswith("/extras/harness.py"))
        self.assertTrue(commands[2][2].endswith("/deepseek-harness.AppImage"))

    def test_old_harness_is_not_overwritten(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
        ):
            launch = Path(tmp) / ".local/share/deepseek-harness/launch"
            launch.parent.mkdir(parents=True)
            launch.write_text("old")
            with patch("extras.apps.download") as load:
                self.assertEqual(apps.pending(["deepseek"]), [])
                harness.install(Path(tmp) / "missing")
                load.assert_not_called()
                self.assertEqual(launch.read_text(), "old")

    def test_bad_appimage_stops_before_extraction(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
        ):
            src = Path(tmp) / "dummy.AppImage"
            src.write_bytes(b"not an image")
            with (
                patch("extras.apps.installed", return_value=False),
                patch("subprocess.check_output") as extract,
            ):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    harness.install(src)
                extract.assert_not_called()
            self.assertFalse(list((Path(tmp) / "Applications/DeepSeek").iterdir()))

    def test_install_for_current_user_only(self):
        with (
            tempfile.TemporaryDirectory(prefix="demo user ") as tmp,
            patch("pathlib.Path.home", return_value=Path(tmp)),
        ):
            src = Path(tmp) / "dummy.AppImage"
            src.write_bytes(b"sample")
            with (
                patch("extras.apps.installed", return_value=False),
                patch("extras.apps.verify"),
                patch("subprocess.check_output", return_value=b"\x89PNG\r\n\x1a\n"),
            ):
                harness.install(src)
            dest = next((Path(tmp) / "Applications/DeepSeek").glob("*.AppImage"))
            self.assertEqual(dest.stat().st_mode & 0o777, 0o700)
            entry = (
                Path(tmp) / ".local/share/applications/deepseek-harness.desktop"
            ).read_text()
            self.assertIn(f'Exec="{dest}"', entry)
            self.assertNotIn("--no-sandbox", entry)
            self.assertFalse((Path(tmp) / ".config/autostart").exists())
