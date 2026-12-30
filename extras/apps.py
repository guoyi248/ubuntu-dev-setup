"""可选桌面应用。固定安装包校验值，不执行下载站返回的脚本。"""

import hashlib
import shutil
import subprocess
import sys
import time
import urllib.error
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
    appimage: bool = False

    @property
    def filename(self):
        return self.package + (".AppImage" if self.appimage else ".deb")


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
    "node": App(
        "Node.js + npm",
        "nodejs",
        "22.24.0-1nodesource1",
        "",
        "https://deb.nodesource.com/node_22.x/pool/main/n/nodejs/nodejs_22.24.0-1nodesource1_amd64.deb",
        37995300,
        "384f24b2dc3cf55adcfc940e4859589bf620e2f301bd41211d80a9ea2b3a3a2d",
    ),
    "chrome": App(
        "Google Chrome",
        "google-chrome-stable",
        "159.0.8154.112-1",
        "",
        "https://dl.google.com/linux/chrome-stable/deb/pool/main/g/google-chrome-stable/google-chrome-stable_159.0.8154.112-1_amd64.deb",
        151773312,
        "41145cd1d7b45a1e6138cb5dd57af3ceadd500693c011638c9befc8be8cede84",
    ),
    "edge": App(
        "Microsoft Edge",
        "microsoft-edge-stable",
        "159.0.4402.72-1",
        "",
        "https://packages.microsoft.com/repos/edge-stable/pool/main/m/microsoft-edge-stable/microsoft-edge-stable_159.0.4402.72-1_amd64.deb",
        206955994,
        "1cb6ff43d6bb9cb388353a1bc905a04c758bcb22a82aae6e7f1cef5ed8e159ea",
    ),
    "claude": App(
        "Claude Desktop",
        "claude-desktop",
        "20.10192.1",
        "",
        "https://downloads.claude.ai/claude-desktop/apt/stable/pool/main/c/claude-desktop/claude-desktop_20.10192.1_amd64.deb",
        198329108,
        "0c9cffaaa1a3d0f8e52b950351eeb9338f110a67ebf2a2dfedb017aed05a2b61",
    ),
    "chatgpt": App(
        "ChatGPT",
        "chatgpt",
        "26.1218.102019",
        "",
        "https://persistent.oaistatic.com/codex-app-prod/linux/deb/pool/main/c/chatgpt/chatgpt_26.1218.102019_amd64.deb",
        540888730,
        "1b51bd484ca2c148fd7bee1f10254dce95750dc8c8853d6e8aa9c10072b6e90b",
    ),
    "antigravity": App(
        "Antigravity",
        "antigravity",
        "1.23.2-1776332190",
        "",
        "https://us-central1-apt.pkg.dev/projects/antigravity-auto-updater-dev/pool/antigravity-debian/antigravity_1.23.2-1776332190_amd64_d29aa2e214aa69c5a7199fce43624422.deb",
        159943712,
        "bdd5f32d26791c36640bd2f713f5ebd6e78fe429c3cc27a72668fda6ad6317a4",
    ),
    "dbeaver": App(
        "DBeaver CE",
        "dbeaver-ce",
        "26.3.1",
        "",
        "https://dbeaver.io/files/dbeaver-ce_latest_amd64.deb",
        136678792,
        "42f27e20e6adcb8652e5177a46a2cee10e7693e7d74894b5b6043da07ffb2a88",
    ),
    "compass": App(
        "MongoDB Compass",
        "mongodb-compass",
        "1.55.0",
        "",
        "https://downloads.mongodb.com/compass/mongodb-compass_1.55.0_amd64.deb",
        135814708,
        "01d71854935a0f7cf67cbc2a63396887a1eb379f39d4d5d5c892fca4cf6b7412",
    ),
    "localsend": App(
        "LocalSend",
        "localsend",
        "1.19.1+66",
        "",
        "https://github.com/localsend/localsend/releases/download/v1.19.1/LocalSend-1.19.1-linux-x86-64.deb",
        24667436,
        "18b5973b332144b75470f1a28d51321da33ba698e286211226fe5278a0181ef8",
    ),
    "clash": App(
        "Clash Verge Rev",
        "clash-verge",
        "2.6.0",
        "",
        "https://github.com/clash-verge-rev/clash-verge-rev/releases/download/v2.6.0/Clash.Verge_2.6.0_amd64.deb",
        105622680,
        "0b2f77abbb1fd0c4bbf9069b5caa537e43fc78511175da7fbfc6de6de3d46e6d",
    ),
    "wps": App(
        "WPS Office",
        "wps-office",
        "12.1.2.30327.AK.preread.sw",
        "",
        "https://wps-linux-personal.wpscdn.cn/wps/download/ep/Linux2023/30327/wps-office_12.1.2.30327.AK.preread.sw.Personal_873350_amd64.deb",
        574534378,
        "7b3b25acb55f66471981e2884990c235013feb097214e833815eb6cc19e988be",
    ),
    "uuyc": App(
        "网易 UU 远程",
        "uuyc",
        "4.53.0.8311-1",
        "",
        "https://api.nrd.nie.163.com/api/v1/release/dl/8?channel=gwqd",
        54139980,
        "1a12441fc115fd023840990afc94afdc2feeb28a211a4f9d624685f4cb4b215c",
    ),
    "deepseek": App(
        "DeepSeek Harness",
        "deepseek-harness",
        "0.4.0-rc.2",
        "",
        "https://download.deepseek.com/desktop/dsh-latest-linux-x64.AppImage",
        411680540,
        "12bd5c60a393b1cbe0fcaa2a39ce18e4ac0a82ce0524b33748fb662ee0648b4b",
        appimage=True,
    ),
}


def installed(app):
    if app.appimage:
        home = Path.home()
        return (
            (home / ".local/share/deepseek-harness/launch").is_file()
            or (home / ".local/share/applications/deepseek-harness.desktop").is_file()
            or any((home / "Applications/DeepSeek").glob("deepseek-harness-*.AppImage"))
            or bool(shutil.which("deepseek-harness"))
        )
    if (
        app.package == "localsend"
        and (
            Path.home()
            / ".local/share/deskutils/localsend/opt/localsend_app/localsend_app"
        ).is_file()
    ):
        return True
    if app.executable and (Path.home() / "Applications" / app.executable).is_file():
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
            f"安装包共约 {total / 1_000_000:.0f} MB。校验后安装，APT 依赖和 deb 安装脚本可能需要管理员权限。"
        )
        if APPS["uuyc"] in selected:
            print(
                "UU 远程的官方安装包会启用并启动后台服务。请只在本人有权管理的电脑上安装，登录和远控授权由本人完成。"
            )
        if APPS["deepseek"] in selected:
            print(
                "DeepSeek Harness 为候选版 AppImage。厂商启动器在用户命名空间不可用时可能关闭应用内沙箱。"
            )
        if any(app.package in MANUAL for app in selected):
            print("WPS 和 ChatGPT 可能要求浏览器下载，届时按提示提供对应版本的 deb。")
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


MANUAL = {
    "wps-office": ("https://linux.wps.cn/", "wps-office*.deb"),
    "chatgpt": ("https://chatgpt.com/download/", "*[Cc]hat[Gg][Pp][Tt]*.deb"),
}


def use_local(app, target):
    """Accept only an exact match to the published manifest, even for manual downloads."""
    if app.package not in MANUAL:
        return False
    page, pattern = MANUAL[app.package]

    def matching():
        for name in ("Downloads", "下载"):
            for path in (Path.home() / name).glob(pattern):
                if (
                    path.is_file()
                    and not path.is_symlink()
                    and path.stat().st_size == app.size
                ):
                    with path.open("rb") as stream:
                        if (
                            hashlib.file_digest(stream, "sha256").hexdigest()
                            == app.sha256
                        ):
                            shutil.copyfile(path, target)
                            print(f"  已匹配本机下载的 {app.label} 安装包。")
                            return True
        return False

    if matching():
        return True
    print(f"厂商限制直接下载。请从 {page} 获取 {app.label} {app.version} amd64 deb。")
    if not sys.stdin.isatty():
        return False
    location = input(
        "保存到 Downloads 或 下载 后回车，或输入 deb 完整路径，q 取消 › "
    ).strip()
    if not location:
        return matching()
    if location.lower() == "q":
        return False
    source = Path(location).expanduser()
    if (
        not source.is_file()
        or source.suffix != ".deb"
        or source.stat().st_size != app.size
    ):
        return False
    verify(source, app.sha256)
    shutil.copyfile(source, target)
    return True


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
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404):
                if use_local(app, path):
                    return
                raise OSError(f"官方下载不可用，{exc}") from exc
            if attempt == 4:
                raise OSError(f"下载失败，{exc}") from exc
            print(f"下载中断，正在重试 ({attempt + 1}/4)…", flush=True)
            time.sleep(2**attempt)


def verify(path, expected):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != expected:
            raise ValueError("SHA-256 校验失败，请检查是否有新版安装工具")


def copy_matching(app, packages, target):
    """Names vary by vendor. Match the original download by size and SHA-256."""
    expected = app.zip_sha256 or app.sha256
    for path in packages.iterdir():
        if path.is_symlink() or not path.is_file() or path.stat().st_size != app.size:
            continue
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                continue
            stream.seek(0)
            with target.open("xb") as dest:
                shutil.copyfileobj(stream, dest)
        print(f"  ✓ 使用本地 {app.label} 安装包，跳过厂商下载。")
        return True
    return False


def prepare(app, folder, *, packages=None):
    deb = folder / app.filename
    source = deb.with_suffix(".zip") if app.zip_sha256 else deb
    print(f"正在准备 {app.label}  {app.url}", flush=True)
    try:
        if packages is None or not copy_matching(app, packages, source):
            download(app, source)
        if app.appimage:
            verify(source, app.sha256)
            print(f"  ✓ {app.label} {app.version} x86_64 AppImage 校验通过")
            return source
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
