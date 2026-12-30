import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import build
import go
import setup
from extras import apps, network


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="ubuntu test ")
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        build.build(self.folder)

    def test_reproducible_bundle_and_manifest(self):
        data = (self.folder / "go.pyz").read_bytes()
        self.assertEqual(data, build.bundle())
        self.assertIn("extras/network.py", go.sources(data))
        checksum = hashlib.sha256(data).hexdigest()
        self.assertEqual(
            (self.folder / "SHA256SUMS").read_text(), f"{checksum}  go.pyz\n"
        )
        self.assertIn(checksum, (self.folder / "i").read_text())
        self.assertIn(checksum, (self.folder / "index.html").read_text())
        self.assertIn(build.COMMAND, (build.ROOT / "README.md").read_text())

    def test_no_git_wget_or_network_needed_to_open_menu(self):
        result = subprocess.run(
            ["/usr/bin/python3", "-I", self.folder / "go.pyz"],
            input="\n",
            text=True,
            capture_output=True,
            check=True,
            env={
                "HOME": str(self.folder),
                "PATH": str(self.folder),
                "https_proxy": "http://127.0.0.1:1",
                "LANG": "C.UTF-8",
            },
        )
        self.assertIn("[52] DeepSeek Harness", result.stdout)
        self.assertIn("已取消", result.stdout)

    def test_online_shell_preserves_menu_input_and_rejects_bad_payload(self):
        launch = self.folder / "i"
        args = ["/bin/bash", "-c", 'sh <(cat "$1") --preview', "test", launch]
        result = subprocess.run(
            args, text=True, input="50\n", capture_output=True, check=True
        )
        self.assertIn("预览结束", result.stdout)
        launch.write_text(launch.read_text().replace("UEsD", "AAAA", 1))
        result = subprocess.run(
            args, text=True, input="50\n", capture_output=True, check=False
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("校验失败", result.stderr)
        self.assertNotIn("选择", result.stdout)

    def test_use_matching_local_package_before_network(self):
        packages = self.folder / "packages"
        packages.mkdir()
        data = b"fake appimage"
        app = replace(
            apps.APPS["deepseek"],
            size=len(data),
            sha256=hashlib.sha256(data).hexdigest(),
        )
        source = packages / "厂商原文件.AppImage"
        source.write_bytes(data)
        with patch("extras.apps.download") as get:
            path = apps.prepare(app, self.folder, packages=packages)
            get.assert_not_called()
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual(source.read_bytes(), data)

    def test_mismatch_and_symlink_are_not_used(self):
        data = b"expected"
        app = replace(
            apps.APPS["qq"], size=len(data), sha256=hashlib.sha256(data).hexdigest()
        )
        packages = self.folder / "packages"
        packages.mkdir()
        (packages / "qq.deb").write_bytes(b"mismatch")
        good = self.folder / "elsewhere"
        good.write_bytes(data)
        (packages / "link").symlink_to(good)
        with patch("extras.apps.download", side_effect=OSError("offline")) as get:
            with self.assertRaisesRegex(OSError, "offline"):
                apps.prepare(app, self.folder, packages=packages)
            get.assert_called_once()
        self.assertFalse((self.folder / app.filename).exists())


class NetworkTests(unittest.TestCase):
    def test_range_probe_reads_one_byte(self):
        app = apps.APPS["qq"]
        response = io.BytesIO(b"ab")
        response.status = 206
        response.headers = {"Content-Range": f"bytes 0-0/{app.size}"}
        with (
            patch("urllib.request.build_opener") as opener,
            patch.object(response, "read", wraps=response.read) as read,
        ):
            opener.return_value.open.return_value = response
            self.assertIsNone(network.probe(app))
            read.assert_called_once_with(1)
            self.assertEqual(
                opener.return_value.open.call_args.args[0].get_header("Range"),
                "bytes=0-0",
            )

    def test_html_or_changed_version_or_forbidden(self):
        with patch("urllib.request.build_opener") as opener:
            for headers, message in [
                ({"Content-Type": "text/html"}, "网页"),
                ({"Content-Length": "100"}, "大小"),
            ]:
                response = io.BytesIO(b"x")
                response.status = 200
                response.headers = headers
                opener.return_value.open.return_value = response
                self.assertIn(message, network.probe(apps.APPS["qq"]))
            opener.return_value.open.side_effect = urllib.error.HTTPError(
                "https://example.org/", 403, "Forbidden", {}, None
            )
            self.assertEqual(network.probe(apps.APPS["qq"]), "HTTP 403")

    def test_check_does_not_install(self):
        with (
            patch.object(sys, "argv", ["setup.py", "--check"]),
            patch("extras.network.probe", return_value=None) as probe,
            patch("subprocess.run") as run,
            self.assertRaises(SystemExit) as done,
        ):
            setup.main()
        self.assertEqual(done.exception.code, 0)
        self.assertEqual(probe.call_count, len(apps.APPS))
        run.assert_not_called()
