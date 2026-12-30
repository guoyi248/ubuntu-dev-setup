"""Install the optional resource indicator for the current desktop user."""

import shutil
import subprocess
from pathlib import Path

STATE = Path.home() / ".local/state/ubuntu-dev-setup"
UNIT = Path.home() / ".config/systemd/user/ubuntu-dev-monitor.service"
SERVICE = """[Unit]
Description=Ubuntu Dev Setup CPU and RAM indicator
PartOf=graphical-session.target
After=graphical-session-pre.target

[Service]
ExecStart=/usr/bin/python3 %h/.local/state/ubuntu-dev-setup/indicator.py
Restart=on-failure
RestartSec=15

[Install]
WantedBy=graphical-session.target
"""


def install():
    if UNIT.is_symlink() or (UNIT.exists() and UNIT.read_text() != SERVICE):
        raise SystemExit("已存在不同的同名服务，未修改。")
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    UNIT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("indicator.py"), STATE / "indicator.py")
    UNIT.write_text(SERVICE)
    for command in (["daemon-reload"], ["enable", UNIT.name], ["restart", UNIT.name]):
        subprocess.run(["systemctl", "--user", *command], check=True)


if __name__ == "__main__":
    install()
