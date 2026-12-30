# 数据盘、备份与 Docker

## 新机器预置目录

先检查挂载点，确认重启后会在登录前自动挂载。下面用 `/data` 举例，按实际路径替换。工具不改分区、不格式化、不写 fstab。需使用支持 Linux 权限和符号链接的本地文件系统。

```bash
lsblk -f
findmnt --mountpoint /data
```

确认无误后，在数据盘准备一个自己拥有、其他用户不可写的目录。此处按家目录末级名称命名。已有目录请先核对所有者和内容，避免对共享目录执行递归权限修改。

```bash
# 仅在目标不存在时创建
test -e "/data/${HOME##*/}" || sudo install -d -m 700 -o "$(id -u)" -g "$(id -g)" "/data/${HOME##*/}"
```

在应用**第一次启动前**执行。选择实际需要的应用，未指定的应用不受影响。

```bash
/usr/bin/python3 extras/data.py --mount /data --apps codex claude qq wechat apifox
/usr/bin/python3 extras/data.py --mount /data --apps codex claude qq wechat apifox --apply
```

| 应用 | 预置的用户目录 | 数据盘位置，位于个人目录内 |
|---|---|---|
| Codex | `~/.codex/sessions`、`archived_sessions` | `05_聊天记录/Codex/` |
| Claude | `~/.claude/projects` 和桌面版的两个本地会话目录 | `05_聊天记录/Claude/` |
| QQ | `~/.config/QQ` | `05_聊天记录/QQ` |
| 微信 | `~/Documents/xwechat_files` | `05_聊天记录/WeChat/` |
| Apifox | `~/.config/apifox` | `06_应用数据/Apifox` |

工具为新目录创建符号链接。发现已有文件、不同的链接或已有目标时会停止。用户目录重定向、应用版本和打包方式可能改变真实路径。QQ 和 Apifox 的整个配置目录可能含登录信息，应当保护数据盘。停用前先退出相关应用，确认链接指向正确位置，再将数据完整复制回本机并核对。不要直接删除含数据的目录。

## 已有聊天记录

现有数据库迁移需要单独计划。请先在应用中导出重要记录，完整退出应用和托盘进程，再备份原目录。先复制到空目标，检查文件内容和权限，保留原目录副本后切换路径。重新打开应用验证历史记录和新消息都可用，再处理旧副本。SQLite 数据库可能配有 WAL 和 SHM 文件，不要只移动数据库主文件。此工具不会自动处理正在运行的应用、索引库或浏览器登录数据。

## 仅备份 Codex 和 Claude 的本地会话

按需开启。备份可能含源码、对话和粘贴过的敏感信息，默认**未加密**，仅存当前用户的本地目录。若源文件和备份位于同一块物理硬盘，硬盘损坏时可能一起丢失。请根据需要再做独立的加密离线备份。

```bash
/usr/bin/python3 extras/backup.py run
/usr/bin/python3 extras/backup.py enable
systemctl --user list-timers ubuntu-dev-chat-backup.timer
# 关闭定时任务，保留已有归档
/usr/bin/python3 extras/backup.py disable
```

每天由用户级 systemd 定时执行，错过时可在下一次登录后补跑。保留最近 7 个归档，位置在 `~/.local/state/ubuntu-dev-setup/archives/`。仅收录上表列出的 Codex 和 Claude 会话目录里的普通 `.jsonl` 文件。不会额外备份凭据文件、数据库、云端对话或完整应用状态。运行时仍在写入的最后一条消息可能不完整。

查看或恢复时先挑选自己生成的归档，解压到新的临时目录，检查内容后再决定是否导入。

```bash
cd ~/.local/state/ubuntu-dev-setup/archives
ls -lt
# 将下面的文件名替换为实际归档名
f=chat-示例.tar.gz
tar -tzf "$f" && dest=$(mktemp -d) && tar -xzf "$f" -C "$dest" && echo "$dest"
```

## Docker 数据盘

`./setup.py --only docker --apply` 使用 Ubuntu 软件源并启用 Docker 服务。默认保留系统存储位置和用户组。安装后可执行以下检查。

```bash
sudo docker info --format '{{.DockerRootDir}}'
sudo docker compose version
sudo docker system df
```

若准备把数据迁移到另一块盘，先确认 Docker 使用的存储后端、挂载依赖、绑定目录和命名卷。按应用要求导出数据库并安排停机窗口，停止写入后再复制数据、合并配置、验证服务并测试重启。Docker 的 `data-root` 与 containerd 的数据路径可能需要分别设置，参见 [Docker 守护进程配置](https://docs.docker.com/engine/daemon/)。工具不会覆盖现有 daemon.json、停止现有容器或自动搬迁卷。

## Docker 管理中心

在菜单输入 `17`，或运行 `./setup.py --only portainer --apply`。工具会自动加入 Docker 检查。只选 `16` 时不安装管理面板。已有 Docker 命令、数据目录或配置文件会保留，遇到缺失的本机服务请先检查 `sudo systemctl status docker`。

- 新装 Docker 使用 Ubuntu 的 docker.io、Compose v2 和 Buildx。管理中心使用 [Portainer CE 官方 LTS 镜像](https://docs.portainer.io/start/install-ce/server/docker/linux)。挂载本机 Docker 套接字和 `portainer_data` 数据卷，不连接远程 Docker。
- Portainer 能管理容器、卷和主机挂载，拥有控制主机的能力。只在可信的个人电脑上启用，保管好管理员密码。依据 [Docker 端口发布说明](https://docs.docker.com/engine/network/port-publishing/)，新建面板要求 Docker Engine 28 或更高版本，仅发布 `127.0.0.1:9443`。
- 遇到已有面板、同名容器或已有数据卷会跳过部署。端口冲突时停止，不关闭其他服务。容器使用 `unless-stopped` 重启策略。
- 新部署后在应用菜单打开「Docker 管理中心」。它通过默认浏览器访问 [本机面板](https://127.0.0.1:9443/)。Portainer 默认使用自签名证书，请核对本机地址和容器身份，保留系统证书验证。
- 立即在本机创建管理员，按提示选择本地 Docker 环境。若要求 Setup token，可在本机终端用 `sudo docker logs --tail 100 portainer 2>&1 | grep setup_token` 查找。不要公开令牌或日志。首次初始化超时可以用 `sudo docker restart portainer` 仅重启新装的面板。

检查状态可运行 `sudo docker ps --filter name=portainer`。若要停用本工具新建的面板，运行 `sudo docker stop portainer`，此操作保留容器和数据卷。
