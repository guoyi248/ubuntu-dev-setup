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

from extras import apps

HERE = Path(__file__).resolve().parent
HOME = Path.home()
PACKAGES = {
    "base": "ca-certificates curl wget git git-lfs unzip zip rsync jq ripgrep tree htop build-essential",
    "dev": "openjdk-21-jdk maven python3-pip python3-venv pipx",
    "desktop": "gnome-system-monitor flameshot keepassxc fonts-noto-cjk ibus-libpinyin",
    "power": "python3-gi upower",
    "monitor": "python3-gi python3-psutil gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 gnome-system-monitor gnome-shell-extension-appindicator",
    "docker": "docker.io docker-compose-v2",
}
DEFAULT = ("base", "dev", "desktop", "code", "idea", "pycharm")
MODULES = (*DEFAULT, "docker", "power", "plugins", "monitor", *apps.APPS)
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


def tasks(modules, debs):
    packages = []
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
    if missing:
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
    for key in missing:
        yield ["sudo", "snap", "install", IDE[key][0], "--classic"]
    if "docker.io" in packages:
        yield ["sudo", "systemctl", "enable", "--now", "docker"]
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
    for key in ("desktop", "power"):
        if key in modules:
            yield ["/usr/bin/python3", str(HERE / "extras/desktop.py"), key]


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
    if {"desktop", "power", "monitor"} & set(modules) and (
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
        "--menu", action="store_true", help="交互选择六款常用软件，不包含默认模块"
    )
    selection.add_argument(
        "--only", nargs="+", choices=MODULES, help="仅执行指定模块，空格分隔"
    )
    p.add_argument("--add", nargs="+", choices=MODULES, default=[], help="额外加入模块")
    p.add_argument(
        "--deb",
        action="append",
        type=Path,
        default=[],
        help="额外安装明确指定的可信本地 deb，可重复",
    )
    args = p.parse_args()
    initial = apps.menu() if args.menu else args.only or DEFAULT
    if not initial:
        print("已取消，未执行任何操作。")
        return
    modules = list(dict.fromkeys([*initial, *args.add]))
    debs = [path.resolve(strict=True) for path in args.deb]
    if any(not f.is_file() or f.suffix != ".deb" for f in debs):
        p.error("仅支持本地 .deb 文件")
    if args.apply:
        check_host(modules)
    print("执行" if args.apply else "预览", "·", " ".join(modules))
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
        if pending and args.apply:
            folder = Path(
                stack.enter_context(
                    tempfile.TemporaryDirectory(prefix="ubuntu-dev-apps-")
                )
            )
            debs.extend(apps.prepare(app, folder) for app in pending)
        elif pending:
            debs.extend(Path("<临时目录>") / (app.package + ".deb") for app in pending)
        for command in tasks(modules, debs):
            print("+", shlex.join(command), flush=True)
            if args.apply:
                subprocess.run(command, check=True)
    print(
        "执行完成。请查看上方跳过项。"
        if args.apply
        else "预览结束，未修改系统。加 --apply 执行。"
    )


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("已取消。")
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"已停止，之前完成的步骤保留。修复后可重跑。\n{exc}")
