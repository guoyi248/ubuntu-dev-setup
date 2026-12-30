"""GNOME settings for the current user, with a first-run snapshot per module."""

import argparse
import ast
import json
import shutil
import subprocess
from pathlib import Path

STATE = Path.home() / ".local/state/ubuntu-dev-setup"
UNIT = "ubuntu-dev-display.service"
UNIT_FILE = Path.home() / ".config/systemd/user" / UNIT
POWER = "org.gnome.settings-daemon.plugins.power"
MEDIA = "org.gnome.settings-daemon.plugins.media-keys"
CUSTOM = MEDIA + ".custom-keybinding:"
PREFIX = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/"
SERVICE = """[Unit]
Description=Ubuntu Dev Setup display policy
PartOf=graphical-session.target
After=graphical-session-pre.target

[Service]
ExecStart=/usr/bin/python3 %h/.local/state/ubuntu-dev-setup/power.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=graphical-session.target
"""


def get(schema, key):
    return subprocess.check_output(["gsettings", "get", schema, key], text=True).strip()


def set_value(schema, key, value):
    subprocess.run(["gsettings", "set", schema, key, value], check=True)


def desktop():
    yield "org.gnome.gnome-system-monitor", "show-whose-processes", "'all'"
    existing = get(MEDIA, "custom-keybindings").removeprefix("@as ")
    paths = ast.literal_eval(existing)
    owned = PREFIX + "ubuntu-dev-monitor/"
    for path in paths:
        binding = ast.literal_eval(get(CUSTOM + path, "binding"))
        if (
            binding.lower().replace("primary", "control")
            in ("<control><shift>escape", "<shift><control>escape")
            or owned == path
        ):
            print("系统监视器快捷键已设置或被占用，保留原配置。")
            return
    for key, value in (
        ("name", "系统监视器"),
        ("command", "gnome-system-monitor"),
        ("binding", "<Control><Shift>Escape"),
    ):
        yield CUSTOM + owned, key, repr(value)
    yield MEDIA, "custom-keybindings", repr([*paths, owned])


def power():
    yield POWER, "sleep-inactive-ac-type", "'nothing'"
    yield POWER, "idle-dim", "false"
    yield POWER, "ambient-enabled", "false"
    yield "org.gnome.desktop.session", "idle-delay", "uint32 0"


def systemctl(*args):
    subprocess.run(["systemctl", "--user", *args], check=True)


def main(module, restore):
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    snapshot = STATE / (module + ".json")
    if (
        module == "power"
        and UNIT_FILE.exists()
        and (UNIT_FILE.read_text() != SERVICE or not snapshot.exists())
    ):
        raise SystemExit("已有同名服务，保留原设置。")
    if restore:
        if not snapshot.is_file():
            raise SystemExit("找不到设置快照。")
        changes = json.loads(snapshot.read_text())
        if module == "power" and UNIT_FILE.exists():
            systemctl("disable", "--now", UNIT)
            UNIT_FILE.unlink()
            systemctl("daemon-reload")
        for schema, key, value in reversed(changes):
            set_value(schema, key, value)
        snapshot.unlink()
        return
    changes = list(power() if module == "power" else desktop())
    if not snapshot.exists():
        original = [(schema, key, get(schema, key)) for schema, key, _ in changes]
        with snapshot.open("x") as stream:
            json.dump(original, stream, indent=2)
    for schema, key, value in changes:
        set_value(schema, key, value)
    if module == "power":
        UNIT_FILE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(__file__).with_name("power.py"), STATE / "power.py")
        UNIT_FILE.write_text(SERVICE)
        systemctl("daemon-reload")
        systemctl("enable", UNIT)
        systemctl("restart", UNIT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("module", choices=["desktop", "power"])
    parser.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    main(args.module, args.restore)
