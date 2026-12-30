"""Stable option numbers for both interactive and unattended installations."""

import re
import shutil
import unicodedata

from extras.apps import APPS

GROUPS = {
    "通讯与协作": [
        ("qq", "QQ"),
        ("wechat", "微信"),
        ("baidunetdisk", "百度网盘"),
        ("wemeet", "腾讯会议"),
        ("finalshell", "FinalShell"),
        ("apifox", "Apifox"),
    ],
    "开发环境": [
        ("base", "Git、编译工具与命令行"),
        ("java", "JDK 21 + Maven"),
        ("python", "Python 3 + pip + venv + pipx"),
        ("node", "Node.js 22 + npm"),
        ("go", "Go"),
    ],
    "编辑器与插件": [
        ("code", "VS Code + 中文及开发扩展"),
        ("idea", "IntelliJ IDEA"),
        ("pycharm", "PyCharm"),
        ("plugins", "JetBrains 常用插件"),
    ],
    "容器和数据库": [
        ("docker", "Docker + Compose v2"),
        ("portainer", "Docker 管理中心 · Portainer CE"),
        ("dbeaver", "DBeaver CE"),
        ("compass", "MongoDB Compass"),
        ("redisinsight", "Redis Insight"),
    ],
    "办公与影音": [
        ("wps", "WPS Office"),
        ("libreoffice", "LibreOffice 中文套件"),
        ("okular", "Okular"),
        ("pdfarranger", "PDF Arranger"),
        ("vlc", "VLC"),
        ("ffmpeg", "FFmpeg"),
    ],
    "桌面应用与网络": [
        ("localsend", "LocalSend"),
        ("flameshot", "Flameshot 截图"),
        ("keepassxc", "KeePassXC"),
        ("chrome", "Chrome"),
        ("edge", "Edge"),
        ("firefox", "Firefox"),
        ("clash", "Clash Verge Rev"),
        ("remmina", "Remmina 远程桌面"),
    ],
    "AI 工具": [
        ("chatgpt", "ChatGPT 桌面版"),
        ("claude", "Claude Desktop"),
        ("antigravity", "Antigravity"),
        ("codex", "Codex CLI"),
    ],
    "桌面设置和备份": [
        ("gnome", "中文输入、系统监视器与快捷键"),
        ("monitor", "顶栏 CPU 和内存"),
        ("power", "插电常亮、电池 15 分钟熄屏"),
        ("timeshift", "Timeshift"),
        ("rclone", "rclone"),
        ("backup", "Codex 和 Claude 本地会话备份"),
    ],
    "终端与游戏": [
        ("tmux", "tmux"),
        ("diagnostics", "btop、温度、硬盘与网络工具"),
        ("steam", "Steam 原生版"),
        ("gaming", "MangoHud、Vulkan 与 Mesa 工具"),
    ],
    "个人快捷工具": [
        ("clipboard", "隐私剪贴板 · X11"),
        ("history", "Bash 彩色提示符与 F8 历史搜索"),
    ],
    "远程与 AI": [
        ("uuyc", "网易 UU 远程"),
        ("deepseek", "DeepSeek Harness"),
    ],
}
LABELS = dict(option for group in GROUPS.values() for option in group)
KEYS = tuple(LABELS)
BUNDLES = {
    "dev": ("java", "python"),
    "desktop": ("gnome", "flameshot", "keepassxc"),
}
DEFAULT = ("base", "dev", "desktop", "code", "idea", "pycharm")


def expand(keys):
    return list(
        dict.fromkeys(item for key in keys for item in BUNDLES.get(key, (key,)))
    )


def parse_choices(text):
    text = text.strip().lower()
    if text in ("", "0", "q", "取消"):
        return []
    names = {str(i): key for i, key in enumerate(KEYS, 1)}
    names.update({f"{i:02d}": key for i, key in enumerate(KEYS, 1)})
    names.update({key: key for key in (*KEYS, *BUNDLES)})
    names.update({app.label.lower(): key for key, app in APPS.items()})
    names.update({"uu": "uuyc", "uu远程": "uuyc", "deepseek-harness": "deepseek"})
    result = []
    for word in re.split(r"[\s,，、]+", text):
        if word in ("a", "apps", "all", "全选"):
            result.extend(KEYS[:6])
        elif word == "d":
            result.extend(DEFAULT)
        elif word in names:
            result.append(names[word])
        elif re.fullmatch(r"[0-9]{1,2}-[0-9]{1,2}", word):
            low, high = map(int, word.split("-"))
            if not 1 <= low <= high <= len(KEYS):
                raise ValueError(f"范围 {word} 无效。")
            result.extend(KEYS[low - 1 : high])
        else:
            raise ValueError(f"无法识别 {word!r}，请重新选择。")
    return expand(result)


def choose():
    print("\n  Ubuntu 24.04 · 开荒工具    多选 / 直接回车取消")
    width = max(35, min(105, shutil.get_terminal_size().columns - 4))

    def columns(value):
        return sum(2 if unicodedata.east_asian_width(ch) in "FW" else 1 for ch in value)

    number = 0
    for group, options in GROUPS.items():
        print(f"\n  {group}")
        row = []
        for _, label in options:
            number += 1
            item = f"[{number:02d}] {label}"
            if row and columns("   ".join([*row, item])) > width:
                print("   " + "   ".join(row))
                row = []
            row.append(item)
        print("   " + "   ".join(row))
    print("\n  示例  7-9 12-14 17   ·   a 选 1–6   ·   d 默认开发环境")
    print("  也可输入模块名。选 17 会检查并按需安装 Docker。")
    while True:
        try:
            return parse_choices(input("  选择 › "))
        except ValueError as exc:
            print(exc)
