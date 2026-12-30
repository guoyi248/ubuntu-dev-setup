"""Launch a bundled Ubuntu Dev Setup menu or download a pinned source release."""

import argparse
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
import zipimport
from http.client import HTTPException
from pathlib import Path

VERSION = "0.5.0"
URL = f"https://codeload.github.com/guoyi248/ubuntu-dev-setup/zip/refs/tags/v{VERSION}"
PREFIX = f"ubuntu-dev-setup-{VERSION}/"
# Hash only the runtime sources, independent of ZIP metadata and documentation.
DIGEST = "1fcd6c0a19b4a8efc5771bf5cd56c8fb255e5556fb9b32f99973135ff5872183"
LIMIT = 2 * 1024 * 1024


def fingerprint(files):
    digest = hashlib.sha256()
    for name, contents in sorted(files.items()):
        digest.update(name.encode("ascii") + b"\0")
        digest.update(hashlib.sha256(contents).digest())
    return digest.hexdigest()


def sources(payload):
    files = {}
    size = 0
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        for item in archive.infolist():
            if not item.filename.startswith(PREFIX):
                continue
            name = item.filename[len(PREFIX) :]
            if not re.fullmatch(r"setup\.py|extras/[a-z_]+\.(py|bash)", name):
                continue
            size += item.file_size
            if name in files or size > LIMIT:
                raise ValueError("发布包文件重复或过大")
            files[name] = archive.read(item)
    if fingerprint(files) != DIGEST:
        raise ValueError("安装代码校验失败，未运行任何安装步骤")
    return files


def download():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL, timeout=30) as response:
                if not response.url.startswith("https://"):
                    raise ValueError("下载地址必须使用 HTTPS")
                payload = response.read(LIMIT + 1)
                if len(payload) > LIMIT:
                    raise ValueError("发布包过大")
                return sources(payload)
        except (OSError, HTTPException, zipfile.BadZipFile):
            if attempt == 2:
                raise
            print("连接中断，正在重试…", flush=True)
            time.sleep(1 + attempt)


def main():
    parser = argparse.ArgumentParser(
        description="启动 Ubuntu 选装菜单，无需 Git 或 pip。"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="仅预览，不执行安装")
    mode.add_argument(
        "--check", action="store_true", help="只测试第三方安装包的下载入口"
    )
    args = parser.parse_args()
    if os.geteuid() == 0:
        sys.exit("请使用普通用户启动，安装时再按提示使用 sudo。")
    packages = Path.cwd() / "packages"
    if isinstance(__loader__, zipimport.zipimporter):
        archive = Path(__loader__.archive).resolve()
        print(f"Ubuntu 开荒工具 v{VERSION} · 校验内置文件…", flush=True)
        files = sources(archive.read_bytes())
        packages = archive.parent / "packages"
    else:
        print(f"正在下载并校验 Ubuntu 开荒工具 v{VERSION}…", flush=True)
        files = download()
    with tempfile.TemporaryDirectory(prefix="ubuntu-dev-setup-") as tmp:
        for name, contents in files.items():
            dest = Path(tmp) / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(contents)
        cmd = ["/usr/bin/python3", "-E", "-s", "setup.py"]
        if args.check:
            cmd.append("--check")
        else:
            cmd.append("--menu")
            if not args.preview:
                cmd.append("--apply")
                if packages.is_dir():
                    cmd.extend(["--packages", str(packages)])
        return subprocess.run(cmd, cwd=tmp, check=False).returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit("已取消。")
    except (OSError, HTTPException, zipfile.BadZipFile, ValueError) as exc:
        sys.exit(f"无法启动菜单。{exc}")
