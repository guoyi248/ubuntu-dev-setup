"""Install the pinned DeepSeek Harness AppImage for the invoking desktop user."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from . import apps
else:
    import apps

APP = apps.APPS["deepseek"]
# Offset of the SquashFS filesystem in the exact release verified by SHA-256.
SQUASHFS_OFFSET = 944632
ICON_PATH = "usr/share/icons/hicolor/1024x1024/apps/deepseek-harness.png"


def entry(binary, icon):
    raw = str(binary)
    if any(ch in raw for ch in "\n\r\t"):
        raise ValueError("不支持包含控制字符的安装路径")
    for char in ("\\", '"', "`", "$"):
        raw = raw.replace(char, "\\" + char)
    command = raw.replace("\\", "\\\\").replace("%", "%%")
    icon_path = str(icon).replace("\\", "\\\\")
    return f"""[Desktop Entry]
Type=Application
Name=DeepSeek Harness
Exec="{command}" %U
Icon={icon_path}
StartupWMClass=deepseek-harness
Terminal=false
Categories=Development;
X-AppImage-Version={APP.version}
"""


def install(source):
    if apps.installed(APP):
        print("已检测到 DeepSeek Harness，保留原安装。")
        return
    home = Path.home()
    base = home / "Applications/DeepSeek"
    desktop = home / ".local/share/applications/deepseek-harness.desktop"
    binary = base / f"deepseek-harness-{APP.version}-linux-x86_64.AppImage"
    icon = base / f"deepseek-harness-{APP.version}.png"
    if any(os.path.lexists(p) for p in (desktop, binary, icon)):
        raise FileExistsError("目标文件已存在，保留原文件。")
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    desktop.parent.mkdir(parents=True, exist_ok=True)
    # Never run the downloaded program during setup, even to extract its icon.
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        staged = Path(tmp) / "app"
        shutil.copyfile(source, staged)
        apps.verify(staged, APP.sha256)
        staged.chmod(0o700)
        png = subprocess.check_output(
            ["unsquashfs", "-o", str(SQUASHFS_OFFSET), "-cat", str(staged), ICON_PATH]
        )
        if not png.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("未能读取官方应用图标")
        staged_icon = Path(tmp) / "icon"
        staged_icon.write_bytes(png)
        launcher = entry(binary, icon)
        created = []
        try:
            for src, dest in ((staged, binary), (staged_icon, icon)):
                os.link(src, dest)
                created.append(dest)
            with desktop.open("x", encoding="utf-8") as f:
                created.append(desktop)
                f.write(launcher)
        except (OSError, KeyboardInterrupt):
            for path in reversed(created):
                path.unlink(missing_ok=True)
            raise
    print("DeepSeek Harness 已安装，请从应用菜单打开。")


if __name__ == "__main__":
    if os.geteuid() == 0:
        sys.exit("请使用普通用户安装。")
    try:
        install(Path(sys.argv[1]))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"DeepSeek Harness 安装失败。{exc}")
