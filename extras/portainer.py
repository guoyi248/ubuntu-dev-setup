"""Provision a local Portainer CE dashboard without changing existing deployments."""

import os
import socket
import subprocess
import sys
from pathlib import Path

SOCKET = "/var/run/docker.sock"
URL = "https://127.0.0.1:9443/"
IMAGE = "portainer/portainer-ce:lts"
VOLUME = "portainer_data"
LABEL = "io.github.ubuntu-dev-setup.portainer"
DOCKER = ["sudo", "/usr/bin/docker", "--host", "unix://" + SOCKET]
DESKTOP = f"""[Desktop Entry]
Type=Application
Name=Docker 管理中心
GenericName=Portainer CE
Comment=本机 Docker 容器与资源管理
Exec=xdg-open {URL}
Icon=applications-development
Categories=Development;
Terminal=false
Keywords=Portainer;Docker;容器;
"""


def query(*args):
    return subprocess.check_output([*DOCKER, *args], text=True).strip()


def run_command():
    return [
        *DOCKER,
        "run",
        "-d",
        "--name",
        "portainer",
        "--label",
        f"{LABEL}=1",
        "--restart",
        "unless-stopped",
        "--publish",
        "127.0.0.1:9443:9443",
        "--mount",
        f"type=bind,source={SOCKET},target={SOCKET}",
        "--mount",
        f"type=volume,source={VOLUME},target=/data",
        IMAGE,
    ]


def check_port():
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", 9443))
        except OSError as exc:
            raise SystemExit("本机 9443 端口不可用，保留原服务。") from exc


def launch_entry():
    base = Path.home() / ".local/share/applications"
    base.mkdir(parents=True, exist_ok=True)
    file = base / "ubuntu-dev-portainer.desktop"
    if not os.path.lexists(file):
        with file.open("x") as output:
            output.write(DESKTOP)
    print(f"Docker 管理中心 · {URL}  使用浏览器访问本机面板。")


def install():
    version = query("version", "--format", "{{.Server.Version}}")
    major = version.partition(".")[0]
    if not major.isdigit() or int(major) < 28:
        raise SystemExit(
            "为保证本机端口隔离，请先升级 Docker Engine 至 28 或更高版本。"
        )
    listing = query(
        "ps",
        "-a",
        "--format",
        '{{.Names}} {{.Image}} {{.State}} [{{.Label "' + LABEL + '"}}]',
    )
    for row in listing.splitlines():
        name, image, state, owned = row.split(maxsplit=3)
        if (
            name == "portainer"
            and owned == "[1]"
            and image == IMAGE
            and state == "running"
        ):
            print("已检测到本工具安装的管理中心，保留原容器。")
            launch_entry()
            return
        if name == "portainer" or "portainer/portainer" in image:
            print(f"发现已有 Portainer 或同名容器 {name}，跳过管理中心，保留原设置。")
            return
    if VOLUME in query("volume", "ls", "--format", "{{.Name}}").splitlines():
        print("已有 portainer_data 数据卷，跳过部署，以免自动接管旧数据。")
        return
    check_port()
    subprocess.run(run_command(), check=True)
    launch_entry()
    print(
        "请马上在本机打开管理中心并创建管理员。若要求 Setup token，请按 docs/storage.md 查看本机初始化说明。"
    )


if __name__ == "__main__":
    if os.geteuid() == 0:
        sys.exit("请使用普通用户运行，Docker 操作会单独请求 sudo。")
    if not Path(SOCKET).is_socket() or not Path("/usr/bin/docker").is_file():
        sys.exit("未找到运行中的本机 Docker Engine，请检查服务。不会连接远程 Docker。")
    try:
        install()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"管理中心未完成配置，请先检查 Docker 和网络。{exc}")
