#!/usr/bin/python3
"""Ubuntu 24.04 GNOME 开荒工具。默认只预览，显式 --apply 才执行。"""

import argparse
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path

from extras import apps, menu

HERE = Path(__file__).resolve().parent
HOME = Path.home()
PACKAGES = {
    "base": "ca-certificates curl wget git git-lfs unzip zip rsync jq ripgrep tree htop build-essential pkg-config vim nano p7zip-full",
    "java": "openjdk-21-jdk maven",
    "python": "python3 python3-pip python3-venv pipx",
    "go": "golang-go",
    "tmux": "tmux",
    "clipboard": "python3-gi gir1.2-gtk-3.0 gir1.2-wnck-3.0",
    "history": "python3-gi gir1.2-gtk-3.0",
    "diagnostics": "btop lm-sensors smartmontools nvme-cli pciutils usbutils lshw dmidecode net-tools dnsutils iputils-ping",
    "libreoffice": "libreoffice libreoffice-l10n-zh-cn fonts-noto-cjk",
    "okular": "okular",
    "pdfarranger": "pdfarranger",
    "vlc": "vlc",
    "ffmpeg": "ffmpeg",
    "flameshot": "flameshot",
    "keepassxc": "keepassxc",
    "remmina": "remmina",
    "timeshift": "timeshift",
    "rclone": "rclone",
    "steam": "steam-installer steam-devices libvulkan1:i386 libgl1:i386 libegl1:i386 libxss1:i386 libxrandr2:i386 libasound2t64:i386 libpulse0:i386",
    "gaming": "mangohud vulkan-tools mesa-utils",
    "portainer": "xdg-utils",
    "gnome": "gnome-system-monitor fonts-noto-cjk ibus-libpinyin language-pack-zh-hans language-pack-gnome-zh-hans",
    "power": "python3-gi upower",
    "monitor": "python3-gi python3-psutil gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 gnome-system-monitor gnome-shell-extension-appindicator",
    "docker": "docker.io docker-compose-v2 docker-buildx",
}
DEFAULT = menu.DEFAULT
MODULES = (*menu.KEYS, *menu.BUNDLES)
EXTENSIONS = [
    "ms-ceintl.vscode-language-pack-zh-hans",
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-python.debugpy",
    "ms-python.vscode-python-envs",
    "charliermarsh.ruff",
    "redhat.java",
    "vscjava.vscode-java-debug",
    "vscjava.vscode-java-test",
    "vscjava.vscode-maven",
    "vscjava.vscode-java-dependency",
    "vscjava.vscode-gradle",
    "redhat.vscode-yaml",
    "editorconfig.editorconfig",
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "ms-azuretools.vscode-containers",
]
IDE = {"code": ("code",), "idea": ("intellij-idea", "idea"), "pycharm": ("pycharm",)}
COMMON_PLUGINS = [
    "mobi.hsz.idea.gitignore",
    "String Manipulation",
    "ru.adelf.idea.dotenv",
]


def find_ide(key):
    for name in IDE[key]:
        for candidate in (
            shutil.which(name),
            HOME / ".local/bin" / name,
            Path("/snap/bin") / name,
        ):
            if (
                candidate
                and Path(candidate).is_file()
                and os.access(candidate, os.X_OK)
            ):
                return str(candidate)
    return None


def resolve(keys):
    keys = menu.expand(keys)
    if "portainer" in keys and "docker" not in keys:
        keys.insert(keys.index("portainer"), "docker")
    if (
        "codex" in keys
        and "node" not in keys
        and not shutil.which("npm")
        and not shutil.which("codex")
        and not (HOME / ".local/bin/codex").exists()
    ):
        keys.insert(keys.index("codex"), "node")
    return keys


def tasks(modules, debs, *, harness=None):
    modules = resolve(modules)
    packages = ["libfuse2t64", "squashfs-tools"] if harness else []
    if (
        "node" in modules
        and not shutil.which("npm")
        and not any(Path(deb).name == "nodejs.deb" for deb in debs)
    ):
        packages.append("npm")
    if "steam" in modules:
        if Path("/snap/steam/current").exists():
            raise SystemExit(
                "检测到 Steam Snap，请先确认是否需要迁移。不会自动卸载或更换版本。"
            )
        yield ["sudo", "dpkg", "--add-architecture", "i386"]
    for name, group in PACKAGES.items():
        if name not in modules:
            continue
        if name == "docker" and (
            shutil.which("docker")
            or Path("/var/lib/docker").exists()
            or Path("/etc/docker/daemon.json").exists()
        ):
            print("跳过 Docker，检测到已有命令、数据或配置。")
            continue
        packages.extend(group.split())
    missing = [name for name in IDE if name in modules and not find_ide(name)]
    regular_snaps = [
        name
        for name in ("redisinsight", "firefox")
        if name in modules
        and not Path("/snap", name, "current").exists()
        and not shutil.which(name)
    ]
    if missing or regular_snaps:
        packages.append("snapd")
    if packages or debs:
        yield ["sudo", "apt-get", "update"]
        yield [
            "sudo",
            "apt-get",
            "install",
            "--no-remove",
            "-y",
            *dict.fromkeys(packages),
            *map(str, debs),
        ]
    if harness:
        yield ["/usr/bin/python3", str(HERE / "extras/harness.py"), str(harness)]
    for key in missing:
        yield ["sudo", "snap", "install", IDE[key][0], "--classic"]
    for name in regular_snaps:
        yield ["sudo", "snap", "install", name]
    if "docker.io" in packages:
        yield ["sudo", "systemctl", "enable", "--now", "docker"]
    if "codex" in modules:
        if shutil.which("codex") or (HOME / ".local/bin/codex").exists():
            print("保留已有 Codex CLI。")
        else:
            yield [
                "npm",
                "install",
                "--global",
                "--prefix",
                str(HOME / ".local"),
                "@openai/codex",
            ]
    if "code" in modules:
        yield ["/usr/bin/python3", str(HERE / "extras/locale_code.py")]
        code = find_ide("code") or "/snap/bin/code"
        yield [
            code,
            *(arg for ext in EXTENSIONS for arg in ("--install-extension", ext)),
        ]
    if "plugins" in modules:
        for key in ("idea", "pycharm"):
            exe = find_ide(key)
            if exe or key in missing:
                plugins = COMMON_PLUGINS.copy()
                if key == "idea":
                    plugins += ["MavenRunHelper", "CheckStyle-IDEA"]
                yield [exe or "/snap/bin/" + IDE[key][0], "installPlugins", *plugins]
            else:
                print("未找到", key, "，跳过对应插件。")
    if "monitor" in modules:
        yield ["/usr/bin/python3", str(HERE / "extras/monitor.py")]
    for key in ("gnome", "power"):
        if key in modules:
            yield [
                "/usr/bin/python3",
                str(HERE / "extras/desktop.py"),
                "desktop" if key == "gnome" else key,
            ]
    for tool in ("flameshot", "clipboard", "history"):
        if tool in modules:
            yield ["/usr/bin/python3", str(HERE / "extras/shortcuts.py"), tool]
    if "backup" in modules:
        yield ["/usr/bin/python3", str(HERE / "extras/backup.py"), "enable"]
    if "portainer" in modules:
        yield ["/usr/bin/python3", str(HERE / "extras/portainer.py")]


def check_host(modules):
    distro = platform.freedesktop_os_release()
    if (distro["ID"], distro["VERSION_ID"], platform.machine()) != (
        "ubuntu",
        "24.04",
        "x86_64",
    ):
        raise SystemExit("执行模式仅支持 Ubuntu 24.04 x86_64。")
    if os.geteuid() == 0:
        raise SystemExit("请使用普通用户启动，不要给整个脚本加 sudo。")
    if "clipboard" in modules and os.getenv("XDG_SESSION_TYPE") != "x11":
        raise SystemExit("隐私剪贴板只支持 X11。请取消 49 后重试其他选项。")
    if {"gnome", "power", "monitor", "backup", "clipboard", "history"} & set(
        modules
    ) and (
        "GNOME" not in os.getenv("XDG_CURRENT_DESKTOP", "").upper()
        or not os.getenv("DBUS_SESSION_BUS_ADDRESS")
        or os.getenv("SSH_CONNECTION")
    ):
        raise SystemExit("请在本机 GNOME 桌面终端运行桌面模块。")


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument(
        "--apply", action="store_true", help="执行列出的操作，可能需要本机 sudo 密码"
    )
    selection = p.add_mutually_exclusive_group()
    selection.add_argument(
        "--check", action="store_true", help="只测试第三方安装包的下载入口"
    )
    selection.add_argument(
        "--menu", action="store_true", help="按编号选择开发环境、应用、容器与桌面设置"
    )
    selection.add_argument(
        "--only", nargs="+", choices=MODULES, help="仅执行指定模块，空格分隔"
    )
    p.add_argument("--add", nargs="+", choices=MODULES, default=[], help="额外加入模块")
    p.add_argument(
        "--packages", type=Path, help="优先匹配本地目录中通过校验的厂商安装包"
    )
    p.add_argument(
        "--deb",
        action="append",
        type=Path,
        default=[],
        help="额外安装明确指定的可信本地 deb，可重复",
    )
    args = p.parse_args()
    if args.check:
        if args.apply or args.add or args.deb or args.packages:
            p.error("--check 只能单独使用")
        from extras.network import check

        sys.exit(check())
    if args.packages and not args.packages.is_dir():
        p.error("--packages 需要一个已有目录")
    initial = menu.choose() if args.menu else args.only or DEFAULT
    if not initial:
        print("已取消，未执行任何操作。")
        return
    modules = resolve([*initial, *args.add])
    debs = [path.resolve(strict=True) for path in args.deb]
    if any(not f.is_file() or f.suffix != ".deb" for f in debs):
        p.error("仅支持本地 .deb 文件")
    if args.apply:
        check_host(modules)
    print(
        "\n所选项目与依赖" if args.apply else "\n预览",
        "·",
        "、".join(menu.LABELS[m] for m in modules),
    )
    if "portainer" in modules:
        print(
            "Portainer CE 将获得本机 Docker 管理权限，可控制主机。仅发布到 https://127.0.0.1:9443/，请立即完成管理员初始化。"
        )
    if "steam" in modules:
        print("Steam 需要启用 i386 架构与 Ubuntu multiverse 软件源。不会改动游戏库。")
    if "plugins" in modules:
        print("插件只为已安装或本次选中的 JetBrains IDE 安装。请先退出这两个 IDE。")
    if "clipboard" in modules:
        print(
            "仅支持 X11。首次按 Ctrl+Alt+V 开始在内存中记录复制文本，不随开机启动，敏感信息过滤可能遗漏。"
        )
    if "history" in modules:
        print("将备份并追加 Bash 配置。F8 在本机显示历史命令，可能含敏感信息。")
    if "backup" in modules:
        print("启用每日会话备份，最近 7 份明文归档保存在本机个人目录，可能含敏感对话。")
    if "power" in modules:
        print("注意：插电不因空闲锁屏，离开请按 Super+L。电池挂起策略不变。")
    if debs:
        print("注意：本地 deb 的维护脚本可以获得管理员权限，请自行核实来源。")
    pending = apps.pending(modules)
    if args.menu and args.apply:
        if not pending and not debs and all(m in apps.APPS for m in modules):
            print("所选应用都已安装。")
            return
        if input("确认执行以上选择？[y/N] ").strip().lower() not in {"y", "yes", "是"}:
            print("已取消，未执行任何操作。")
            return
    with ExitStack() as stack:
        folder = Path("<临时目录>")
        if pending and args.apply:
            folder = Path(
                stack.enter_context(
                    tempfile.TemporaryDirectory(prefix="ubuntu-dev-apps-")
                )
            )
        harness = None
        for app in pending:
            path = (
                apps.prepare(app, folder, packages=args.packages)
                if args.apply
                else folder / app.filename
            )
            if app.appimage:
                harness = path
            else:
                debs.append(path)
        for command in tasks(modules, debs, harness=harness):
            print("+", shlex.join(command), flush=True)
            if args.apply:
                subprocess.run(command, check=True)
    print("执行完成。请查看上方跳过项。" if args.apply else "预览结束，未修改系统。")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("已取消。")
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"已停止，之前完成的步骤保留。修复后可重跑。\n{exc}")
