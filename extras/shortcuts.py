"""Install user-selected shortcuts, preserving existing key bindings."""

import argparse
import ast
import os
import shlex
import shutil
import sys
from pathlib import Path

if __package__:
    from .desktop import CUSTOM, MEDIA, PREFIX, get, set_value
else:
    from desktop import CUSTOM, MEDIA, PREFIX, get, set_value

SOURCE = Path(__file__).resolve().parent
BASE = Path.home() / ".local/share/ubuntu-dev-setup"
BASH_LINE = '[ ! -r "$HOME/.local/share/ubuntu-dev-setup/terminal.bash" ] || . "$HOME/.local/share/ubuntu-dev-setup/terminal.bash"'


def shortcut(key, label, command, letter):
    target = PREFIX + "ubuntu-dev-" + key + "/"
    paths = ast.literal_eval(get(MEDIA, "custom-keybindings").removeprefix("@as "))
    for path in paths:
        value = (
            ast.literal_eval(get(CUSTOM + path, "binding"))
            .lower()
            .replace("primary", "control")
        )
        if path == target or value in (
            "<control><alt>" + letter,
            "<alt><control>" + letter,
        ):
            print(f"Ctrl+Alt+{letter.upper()} 已分配，保留现有快捷键。")
            return
    for name, value in (
        ("name", label),
        ("command", command),
        ("binding", "<Control><Alt>" + letter),
    ):
        set_value(CUSTOM + target, name, repr(value))
    set_value(MEDIA, "custom-keybindings", repr([*paths, target]))


def history():
    rc = Path.home() / ".bashrc"
    if rc.is_symlink():
        sys.exit("发现自定义 .bashrc 链接，保留原设置。")
    content = rc.read_text() if rc.exists() else ""
    if BASH_LINE in content.splitlines():
        print("已存在 F8 配置。")
        return
    backup = BASE / "bashrc.before-history"
    if rc.exists() and not os.path.lexists(backup):
        with backup.open("x") as out:
            out.write(content)
    with rc.open("a") as out:
        out.write("\n" + BASH_LINE + "\n")
    print("重新打开 Bash 终端后按 F8。")


def install(tool):
    if tool == "flameshot":
        if "GNOME" in os.environ.get(
            "XDG_CURRENT_DESKTOP", ""
        ).upper() and not os.getenv("SSH_CONNECTION"):
            shortcut(tool, "截图标注", "flameshot gui", "s")
        return
    BASE.mkdir(parents=True, exist_ok=True, mode=0o700)
    if tool == "history":
        for name in ("history.py", "terminal.bash"):
            shutil.copyfile(SOURCE / name, BASE / name)
        history()
    elif tool == "clipboard":
        script = BASE / "clipboard.py"
        shutil.copyfile(SOURCE / script.name, script)
        shortcut(tool, "隐私剪贴板", shlex.join(["/usr/bin/python3", str(script)]), "v")
        print(f"首次按 Ctrl+Alt+V 后开始记录，也可运行 /usr/bin/python3 {script}")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("tool", choices=("flameshot", "history", "clipboard"))
    install(parser.parse_args().tool)
