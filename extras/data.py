"""为新安装的应用预置数据路径，拒绝覆盖已有文件。"""

import argparse
import os
import sys
from pathlib import Path

PATHS = {
    "codex": {
        ".codex/sessions": "05_聊天记录/Codex/sessions",
        ".codex/archived_sessions": "05_聊天记录/Codex/archived_sessions",
    },
    "claude": {
        ".claude/projects": "05_聊天记录/Claude/projects",
        ".config/Claude/claude-code-sessions": "05_聊天记录/Claude/claude-code-sessions",
        ".config/Claude/local-agent-mode-sessions": "05_聊天记录/Claude/local-agent-mode-sessions",
    },
    "qq": {".config/QQ": "05_聊天记录/QQ"},
    "wechat": {"Documents/xwechat_files": "05_聊天记录/WeChat/xwechat_files"},
    "apifox": {".config/apifox": "06_应用数据/Apifox"},
}


def plan(home, root, apps):
    result = {}
    for app in apps:
        for local, remote in PATHS[app].items():
            src, dst = home / local, root / remote
            if src.is_symlink() and src.resolve() == dst and dst.is_dir():
                continue
            if os.path.lexists(src) or os.path.lexists(dst):
                raise ValueError(f"检测到已有路径，请另行迁移，未覆盖 {src} 或 {dst}")
            if src.parent.resolve() != src.parent or dst.parent.resolve() != dst.parent:
                raise ValueError("父路径含符号链接，已停止")
            result[src] = dst
    return result


def apply(paths):
    for src, dst in paths.items():
        src.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        dst.mkdir(mode=0o700, parents=True)
        src.symlink_to(dst, target_is_directory=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--mount", required=True, type=Path, help="已挂载的数据分区，如 /data"
    )
    p.add_argument("--apps", nargs="+", required=True, choices=PATHS)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    os.umask(0o077)
    mount = args.mount.resolve(strict=True)
    if os.geteuid() == 0 or not mount.is_mount() or mount == Path("/"):
        sys.exit("请使用普通用户，并指定根分区之外的现有挂载点。")
    root = mount / Path.home().name
    if root.is_symlink() or (
        root.exists()
        and (
            root.stat().st_uid != os.getuid()
            or not root.is_dir()
            or root.stat().st_mode & 0o022
        )
    ):
        sys.exit(f"需要用户独占写权限的目录 {root}，请检查目录权限。")
    paths = plan(Path.home().resolve(), root, args.apps)
    for src, dst in paths.items():
        print(src, "→", dst)
    if args.apply:
        apply(paths)
    else:
        print("预览结束，请确认应用尚未启动再加 --apply。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
