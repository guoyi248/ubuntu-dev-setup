"""可选桌面应用。固定安装包校验值，不执行下载站返回的脚本。"""

import hashlib
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path


@dataclass(frozen=True)
class App:
    label: str
    package: str
    version: str
    executable: str
    url: str
    size: int
    sha256: str
    zip_sha256: str = ""


APPS = {
    "qq": App(
        "QQ",
        "linuxqq",
        "3.2.36-55723",
        "QQ/qq",
        "https://qqdl.gtimg.cn/qqfile/QQNT/9.9.38/beta/1f13231a/linuxqq_3.2.36-55723_amd64.deb",
        189613316,
        "68da7d61a0798f79e65788fb8c07497e1800954c3b7110e510a576d21312f48c",
    ),
    "wechat": App(
        "微信",
        "wechat",
        "4.1.13.29",
        "WeChat/wechat",
        "https://dldir1v6.qq.com/weixin/Universal/Linux/WeChatLinux_x86_64.deb",
        231889724,
        "d5b21c6e21186a58b2c2fd41712a4ef90f9452735931a6b8500e85c5b0913b0b",
    ),
    "baidunetdisk": App(
        "百度网盘",
        "baidunetdisk",
        "8.11.2",
        "BaiduNetdisk/baidunetdisk",
        "https://pkg-ant.baidu.com/issue/netdisk/LinuxGuanjia/8.11.2/baidunetdisk_8.11.2_amd64.deb",
        265624332,
        "6c0f438f98e46beb09efdef18ff735858a9955ac12ef354a410c4f894d0bbc3a",
    ),
    "wemeet": App(
        "腾讯会议",
        "wemeet",
        "3.26.10.401",
        "wemeet/wemeetapp.sh",
        "https://updatecdn.meeting.qq.com/cos/72e0e0023e1d1e6d4123fba28821aea1/"
        "TencentMeeting_0300000000_3.26.10.401_x86_64_default.publish.officialwebsite.deb",
        197268516,
        "70f37b029209c0ef91be9813eebf6650c6cb9a00f7c718490158773e2fe6acaf",
    ),
    "finalshell": App(
        "FinalShell",
        "finalshell",
        "4.6.4",
        "FinalShell/bin/FinalShell",
        "https://dl.hostbuf.com/finalshell3/finalshell_linux_x64.deb",
        90667696,
        "71d1326da3a864c6e5c64694ac669fb9b0870b175566bf8008e90fedd5aea90d",
    ),
    "apifox": App(
        "Apifox",
        "apifox",
        "2.8.59",
        "Apifox/apifox",
        "https://file-assets.apifox.com/download/Apifox-linux-deb-latest.zip",
        157913855,
        "7ea3f45746b4d440be6ca90df947f4a24ad73880e5de9acaea781db26a3a2898",
        "c0703b67dd6871dc008ddbecbcb0b1f3907da64bca0daa835ba0d50bdaceb89f",
    ),
}


def parse_choices(text):
    text = text.strip().lower()
    if text in ("", "0", "q"):
        return []
    if text in ("a", "all", "全选"):
        return list(APPS)
    lookup = {str(i): key for i, key in enumerate(APPS, 1)}
    lookup.update({key: key for key in APPS})
    lookup.update({app.label.lower(): key for key, app in APPS.items()})
    tokens = re.split(r"[\s,，、]+", text)
    try:
        return list(dict.fromkeys(lookup[t] for t in tokens))
    except KeyError as exc:
        raise ValueError(f"无法识别 {exc.args[0]!r}，请重新选择。") from None


def menu():
    print("\n  常用软件选装    Ubuntu 24.04 · x86_64\n")
    for i, (key, app) in enumerate(APPS.items(), 1):
        print(f"  [{i}] {app.label}  ·  {key}  ·  {app.size / 1_000_000:.0f} MB")
    print("\n  输入多个编号，如 1 2 6。输入 a 全选，直接回车取消。")
    while True:
        try:
            return parse_choices(input("  选择 › "))
        except ValueError as exc:
            print(exc)


def installed(app):
    if (Path.home() / "Applications" / app.executable).is_file():
        return True
    status = subprocess.run(
        ["dpkg-query", "-W", "-f=${db:Status-Status}", app.package],
        capture_output=True,
        text=True,
        check=False,
    )
    if status.returncode not in (0, 1):
        raise OSError(f"无法检查 {app.label} 的安装状态")
    return status.stdout.strip() == "installed"


def pending(modules):
    selected = []
    for key in modules:
        if key not in APPS:
            continue
        app = APPS[key]
        if installed(app):
            print(f"  已检测到 {app.label}，保留现有安装。")
            continue
        print(f"  + {app.label} {app.version}  ·  {app.size / 1_000_000:.0f} MB")
        selected.append(app)
    if selected:
        total = sum(app.size for app in selected)
        print(
            f"将下载约 {total / 1_000_000:.0f} MB。核验后由 APT 安装，厂商脚本可能以管理员权限运行。"
        )
        if APPS["baidunetdisk"] in selected:
            print(
                "注意：百度网盘此版本的官方桌面启动器带 --no-sandbox，关闭了应用内沙箱。"
            )
    return selected


class SecureRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ValueError("拒绝非 HTTPS 重定向")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(app, path):
    opener = urllib.request.build_opener(SecureRedirect)
    for attempt in range(5):
        offset = path.stat().st_size if path.exists() else 0
        if offset == app.size:
            return
        headers = {"Range": f"bytes={offset}-"} if offset else {}
        request = urllib.request.Request(app.url, headers=headers)
        try:
            with opener.open(request, timeout=60) as response:
                if response.status == 206:
                    expected = f"bytes {offset}-{app.size - 1}/{app.size}"
                    if response.headers.get("Content-Range") != expected:
                        raise ValueError("断点续传范围与清单不符")
                elif response.status == 200:
                    offset = 0
                else:
                    raise ValueError(f"异常下载响应 {response.status}")
                received = offset
                with path.open("ab" if offset else "wb") as out:
                    last = 0
                    while block := response.read(256 * 1024):
                        received += len(block)
                        if received > app.size:
                            raise ValueError("文件大小与清单不符，厂商可能已更新版本")
                        out.write(block)
                        if sys.stdout.isatty() and time.monotonic() - last >= 0.5:
                            print(
                                f"\r  {app.label} {received / app.size:.0%}",
                                end="",
                                flush=True,
                            )
                            last = time.monotonic()
                if received < app.size:
                    raise OSError("下载文件不完整或版本已变更")
                if last:
                    print()
                return
        except (OSError, HTTPException) as exc:
            if attempt == 4:
                raise OSError(f"下载失败，{exc}") from exc
            print(f"下载中断，正在重试 ({attempt + 1}/4)…", flush=True)
            time.sleep(2**attempt)


def verify(path, expected):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != expected:
            raise ValueError("SHA-256 校验失败，请检查是否有新版安装工具")


def prepare(app, folder):
    deb = folder / (app.package + ".deb")
    source = deb.with_suffix(".zip") if app.zip_sha256 else deb
    print(f"正在下载 {app.label}  {app.url}", flush=True)
    try:
        download(app, source)
        if app.zip_sha256:
            verify(source, app.zip_sha256)
            with zipfile.ZipFile(source) as archive:
                files = [m for m in archive.infolist() if m.filename.endswith(".deb")]
                if len(files) != 1 or files[0].file_size > 512 * 1024 * 1024:
                    raise ValueError("压缩包中的 deb 数量或大小异常")
                with archive.open(files[0]) as src, deb.open("xb") as out:
                    shutil.copyfileobj(src, out)
        verify(deb, app.sha256)
        actual = subprocess.check_output(
            [
                "dpkg-deb",
                "--show",
                "--showformat=${Package} ${Version} ${Architecture}",
                str(deb),
            ],
            text=True,
        )
        if actual != f"{app.package} {app.version} amd64":
            raise ValueError("安装包名称、版本或架构不符")
    except (
        OSError,
        ValueError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as exc:
        raise OSError(f"{app.label} 未通过下载或校验，本次未开始安装。{exc}") from exc
    print(f"  ✓ {actual} 校验通过")
    return deb
