"""Local, user-only archives of conversation JSONL files. No uploads."""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import UTC, datetime
from pathlib import Path

SOURCES = (
    ".codex/sessions",
    ".codex/archived_sessions",
    ".claude/projects",
    ".config/Claude/claude-code-sessions",
    ".config/Claude/local-agent-mode-sessions",
)
SERVICE = """[Unit]
Description=Archive local conversation logs

[Service]
Type=oneshot
UMask=0077
ExecStart=/usr/bin/python3 %h/.local/state/ubuntu-dev-setup/backup.py run
"""
TIMER = """[Unit]
Description=Daily conversation backup

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
"""
NAME = "ubuntu-dev-chat-backup"


def files(home):
    for folder in SOURCES:
        path = home / folder
        if path.is_symlink() and not path.is_dir():
            raise RuntimeError(f"数据盘可能未挂载，已停止备份 {path}")
        if not path.is_dir():
            continue
        for log in path.rglob("*.jsonl"):
            if (
                log.is_file()
                and not log.is_symlink()
                and log.resolve().is_relative_to(path.resolve())
            ):
                yield log


def backup(home):
    paths = list(files(home))
    if not paths:
        print("没有可备份的 JSONL 记录。")
        return
    dest = home / ".local/state/ubuntu-dev-setup/archives"
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)
    if (
        dest.is_symlink()
        or dest.stat().st_uid != os.getuid()
        or dest.stat().st_mode & 0o077
    ):
        raise RuntimeError("备份目录需要用户独占权限。")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target = dest / f"chat-{stamp}.tar.gz"
    with tempfile.TemporaryDirectory(dir=dest) as work:
        temp = Path(work) / "backup.tar.gz"
        with tarfile.open(temp, "w:gz") as archive:
            for log in paths:
                archive.add(
                    log,
                    arcname=str(log.relative_to(home)),
                    recursive=False,
                    filter=lambda member: member if member.isfile() else None,
                )
        temp.rename(target)
    print(f"已保存 {len(paths)} 个文件到 {target}")
    archives = sorted(
        f
        for f in dest.iterdir()
        if re.fullmatch(r"chat-\d{8}T\d{12}Z\.tar\.gz", f.name) and f.is_file()
    )
    for old in archives[:-7]:
        old.unlink()


def timer(home, enable):
    def control(*args):
        subprocess.run(["systemctl", "--user", *args], check=True)

    if not enable:
        control("disable", "--now", NAME + ".timer")
        return
    state = home / ".local/state/ubuntu-dev-setup"
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    units = home / ".config/systemd/user"
    units.mkdir(parents=True, exist_ok=True)
    for kind, text in (("service", SERVICE), ("timer", TIMER)):
        unit = units / f"{NAME}.{kind}"
        if unit.is_symlink() or (unit.exists() and unit.read_text() != text):
            raise RuntimeError(f"已有不同配置，保留 {unit}")
        unit.write_text(text)
    shutil.copyfile(__file__, state / "backup.py")
    control("daemon-reload")
    control("enable", "--now", NAME + ".timer")


if __name__ == "__main__":
    os.umask(0o077)
    if os.geteuid() == 0:
        sys.exit("请用普通用户运行。")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "enable", "disable"))
    action = parser.parse_args().action
    if action == "run":
        backup(Path.home())
    else:
        timer(Path.home(), action == "enable")
