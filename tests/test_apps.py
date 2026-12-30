import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
import zipfile
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import setup
from extras import apps, menu


class SelectionTests(unittest.TestCase):
    def test_multiple_and_duplicate(self):
        self.assertEqual(
            menu.parse_choices("1，微信 6,QQ、apifox"), ["qq", "wechat", "apifox"]
        )
        self.assertEqual(menu.parse_choices("a"), list(menu.KEYS[:6]))
        self.assertEqual(menu.parse_choices(""), [])
        with self.assertRaises(ValueError):
            menu.parse_choices("1 999")

    def test_menu_never_adds_default_modules(self):
        with (
            patch.object(sys, "argv", ["setup.py", "--menu", "--apply"]),
            patch("builtins.input", side_effect=["999", "1 2 6", "y"]),
            patch("setup.check_host") as host,
            patch(
                "extras.apps.installed", side_effect=lambda app: app.package == "wechat"
            ),
            patch(
                "extras.apps.prepare",
                side_effect=lambda app, path, **kwargs: path / (app.package + ".deb"),
            ) as prepare,
            patch("subprocess.run") as run,
            patch("builtins.print"),
        ):
            setup.main()
        host.assert_called_once_with(["qq", "wechat", "apifox"])
        self.assertEqual(
            [c.args[0].package for c in prepare.call_args_list], ["linuxqq", "apifox"]
        )
        self.assertEqual(run.call_count, 2)
        install = run.call_args.args[0]
        self.assertEqual(
            install[:5], ["sudo", "apt-get", "install", "--no-remove", "-y"]
        )
        self.assertEqual(
            [Path(p).name for p in install[5:]], ["linuxqq.deb", "apifox.deb"]
        )

    def test_cancel_and_preview(self):
        for args, answers in [
            (["--menu", "--apply"], [""]),
            (["--menu", "--apply"], ["a", "n"]),
            (["--only", "wechat", "qq"], []),
        ]:
            with (
                self.subTest(args=args, answers=answers),
                patch.object(sys, "argv", ["setup.py", *args]),
                patch("builtins.input", side_effect=answers),
                patch("setup.check_host"),
                patch("extras.apps.installed", return_value=False),
                patch("extras.apps.prepare") as prepare,
                patch("subprocess.run") as run,
                patch("builtins.print"),
            ):
                setup.main()
                prepare.assert_not_called()
                run.assert_not_called()

    def test_failed_package_aborts_before_apt(self):
        with (
            patch.object(sys, "argv", ["setup.py", "--add", "qq", "wechat", "--apply"]),
            patch("setup.check_host"),
            patch("extras.apps.installed", return_value=False),
            patch(
                "extras.apps.prepare", side_effect=[Path("qq.deb"), OSError("failed")]
            ),
            patch("subprocess.run") as run,
            patch("builtins.print"),
        ):
            with self.assertRaises(OSError):
                setup.main()
            run.assert_not_called()

    def test_full_set_excludes_apps_by_default(self):
        self.assertFalse(set(setup.DEFAULT) & set(apps.APPS))
        self.assertEqual(
            set(apps.APPS),
            {
                "qq",
                "wechat",
                "baidunetdisk",
                "wemeet",
                "finalshell",
                "apifox",
                "wps",
                "localsend",
                "chrome",
                "edge",
                "node",
                "compass",
                "dbeaver",
                "clash",
                "antigravity",
                "claude",
                "chatgpt",
                "uuyc",
                "deepseek",
            },
        )
        for app in apps.APPS.values():
            self.assertRegex(app.sha256, r"^[a-f0-9]{64}$")
            self.assertTrue(app.url.startswith("https://"))
            self.assertRegex(app.package, r"^[a-z][a-z0-9-]*$")


class DownloadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.quiet = patch("builtins.print")
        self.quiet.start()
        self.addCleanup(self.quiet.stop)

    def test_zip_and_metadata(self):
        data = b"deb"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("../../untrusted/path.deb", data)
        payload = buf.getvalue()
        app = replace(
            apps.APPS["apifox"],
            sha256=hashlib.sha256(data).hexdigest(),
            zip_sha256=hashlib.sha256(payload).hexdigest(),
            size=len(payload),
        )
        with (
            patch("urllib.request.build_opener") as opener,
            patch(
                "subprocess.check_output", return_value=f"apifox {app.version} amd64"
            ),
        ):
            response = io.BytesIO(payload)
            response.status = 200
            opener.return_value.open.return_value = response
            deb = apps.prepare(app, self.folder)
        self.assertEqual(deb, self.folder / "apifox.deb")
        self.assertEqual(deb.read_bytes(), data)

    def test_resume_after_short_read(self):
        app = replace(apps.APPS["finalshell"], size=6)
        target = self.folder / "test.deb"
        start = io.BytesIO(b"abc")
        start.status = 200
        end = io.BytesIO(b"def")
        end.status = 206
        end.headers = {"Content-Range": "bytes 3-5/6"}
        with patch("urllib.request.build_opener") as opener, patch("time.sleep"):
            opener.return_value.open.side_effect = [start, end]
            apps.download(app, target)
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.get_header("Range"), "bytes=3-")
        self.assertEqual(target.read_bytes(), b"abcdef")

    def test_server_ignoring_range_restarts(self):
        target = self.folder / "test.deb"
        target.write_bytes(b"abc")
        response = io.BytesIO(b"abcdef")
        response.status = 200
        with patch("urllib.request.build_opener") as opener:
            opener.return_value.open.return_value = response
            apps.download(replace(apps.APPS["qq"], size=6), target)
        self.assertEqual(target.read_bytes(), b"abcdef")

    def test_bad_hash_rejected_before_dpkg(self):
        with (
            patch(
                "extras.apps.download",
                side_effect=lambda _, path: path.write_bytes(b"bad"),
            ),
            patch("subprocess.check_output") as check,
        ):
            with self.assertRaisesRegex(OSError, "SHA-256"):
                apps.prepare(apps.APPS["qq"], self.folder)
            check.assert_not_called()

    def test_architecture_guard(self):
        app = replace(apps.APPS["wechat"], sha256=hashlib.sha256(b"fake").hexdigest())
        with (
            patch(
                "extras.apps.download",
                side_effect=lambda _, path: path.write_bytes(b"fake"),
            ),
            patch(
                "subprocess.check_output", return_value=f"wechat {app.version} arm64"
            ),
            self.assertRaisesRegex(OSError, "架构"),
        ):
            apps.prepare(app, self.folder)

    def test_insecure_redirect_blocked(self):
        with self.assertRaises(ValueError):
            apps.SecureRedirect().redirect_request(
                None, None, 302, "", {}, "http://example.com/"
            )

    def test_existing_deb_is_detected(self):
        with (
            patch("pathlib.Path.home", return_value=self.folder),
            patch(
                "subprocess.run",
                return_value=subprocess.CompletedProcess([], 0, "installed"),
            ),
        ):
            self.assertTrue(apps.installed(apps.APPS["qq"]))
