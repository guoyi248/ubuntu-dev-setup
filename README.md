# Ubuntu 开荒工具 · ubuntu-dev-setup

**Ubuntu 24.04 LTS · GNOME · x86_64** 的中文选装工具。52 个选项覆盖开发、办公、容器、数据库客户端、AI、游戏和桌面设置。用系统 Python 运行，无需预装 pip 包。

## 一条命令打开选装菜单

在 Ubuntu 自带的 Bash 终端中粘贴一行，使用普通用户打开菜单。**无需 Git、curl 或 pip**。先看[启动脚本](go.py)，确认信任此仓库后再运行。

```bash
python3 -I <(wget -nv -O- https://raw.githubusercontent.com/guoyi248/ubuntu-dev-setup/main/go.py)
```

输入编号，支持空格、逗号和连续区间。看到清单后输入 `y` 确认，直接回车取消。输入 `d` 选择默认开发环境，输入 `51 52` 只选 UU 远程和 DeepSeek Harness。想预览时，在上面整行末尾加上 ` --preview`。

- **没有 wget** 时，用浏览器将 [go.py](https://raw.githubusercontent.com/guoyi248/ubuntu-dev-setup/main/go.py) 保存到本机，在文件所在目录运行 `python3 -I go.py`。
- 启动器用 Python 标准库下载固定版本的源码，核对运行文件的 SHA-256 后在临时目录中打开菜单，退出即清理。需要联网访问 GitHub。仅安装所选项目及所需依赖。
- **51 · UU 远程** 的官方 deb 会启用并启动后台服务。**52 · DeepSeek Harness** 是候选版 AppImage，厂商启动器在系统禁止用户命名空间时可能关闭应用内沙箱。请阅读[两款应用的安装说明](docs/desktop.md#uu-远程和-deepseek-harness)。

| 想做什么 | 在菜单输入 |
|---|---|
| QQ、微信、Apifox | `1 2 6` |
| Git、Java、Python、Node.js、Go、三个编辑器和 Docker 管理中心 | `7-14 17` |
| 三个编辑器和常用插件 | `12-15` |
| Docker、Portainer 和三个数据库客户端 | `16-20` |
| LibreOffice 中文套件、PDF、影音与局域网传文件 | `22-27` |
| Steam 和性能监测工具 | `47 48` |
| 默认开发环境，再加 Docker 管理中心 | `d 17` |

`a` 仍选旧版的 1–6 项。`d` 包括 7–9、12–14、28、29、39。也可输入模块名，例如 `java python idea pycharm portainer`。重复选择会合并。多项组合可能需要数 GB 的流量与磁盘空间。

**安装前请留意**

- **17 · Portainer CE** 自动加入 Docker 检查。新部署的面板可控制本机 Docker，安装后请立即在「Docker 管理中心」创建管理员。详见[本机面板与权限](docs/storage.md#docker-管理中心)。
- **21 / 35 · WPS 和 ChatGPT** 部分网络下厂商会要求浏览器下载。工具可核对本地的对应版本安装包。**03 · 百度网盘** 该版本官方桌面启动器带 `--no-sandbox`。请阅读[下载与沙箱说明](docs/desktop.md#常用软件选装)。
- **41 · 电源** 插电时不因空闲锁屏，离开请按 Super + L。**44 · 会话备份** 会创建用户私有的本机未加密归档。**49 · 剪贴板** 仅支持 X11，按快捷键启动。**50 · F8** 先备份再追加 Bash 配置。

<details>
<summary>展开 52 项菜单和命令行名称</summary>

| 编号 | 分类 | 菜单项和命令行名称 |
|---|---|---|
| 01 | 通讯与协作 | QQ · `qq` |
| 02 |  | 微信 · `wechat` |
| 03 |  | 百度网盘 · `baidunetdisk` |
| 04 |  | 腾讯会议 · `wemeet` |
| 05 |  | FinalShell · `finalshell` |
| 06 |  | Apifox · `apifox` |
| 07 | 开发环境 | Git、编译工具与命令行 · `base` |
| 08 |  | JDK 21 + Maven · `java` |
| 09 |  | Python 3 + pip + venv + pipx · `python` |
| 10 |  | Node.js 22 + npm · `node` |
| 11 |  | Go · `go` |
| 12 | 编辑器与插件 | VS Code + 中文及开发扩展 · `code` |
| 13 |  | IntelliJ IDEA · `idea` |
| 14 |  | PyCharm · `pycharm` |
| 15 |  | JetBrains 常用插件 · `plugins` |
| 16 | 容器和数据库 | Docker + Compose v2 · `docker` |
| 17 |  | Docker 管理中心 · Portainer CE · `portainer` |
| 18 |  | DBeaver CE · `dbeaver` |
| 19 |  | MongoDB Compass · `compass` |
| 20 |  | Redis Insight · `redisinsight` |
| 21 | 办公与影音 | WPS Office · `wps` |
| 22 |  | LibreOffice 中文套件 · `libreoffice` |
| 23 |  | Okular · `okular` |
| 24 |  | PDF Arranger · `pdfarranger` |
| 25 |  | VLC · `vlc` |
| 26 |  | FFmpeg · `ffmpeg` |
| 27 | 桌面应用与网络 | LocalSend · `localsend` |
| 28 |  | Flameshot 截图 · `flameshot` |
| 29 |  | KeePassXC · `keepassxc` |
| 30 |  | Chrome · `chrome` |
| 31 |  | Edge · `edge` |
| 32 |  | Firefox · `firefox` |
| 33 |  | Clash Verge Rev · `clash` |
| 34 |  | Remmina 远程桌面 · `remmina` |
| 35 | AI 工具 | ChatGPT 桌面版 · `chatgpt` |
| 36 |  | Claude Desktop · `claude` |
| 37 |  | Antigravity · `antigravity` |
| 38 |  | Codex CLI · `codex` |
| 39 | 桌面设置和备份 | 中文输入、系统监视器与快捷键 · `gnome` |
| 40 |  | 顶栏 CPU 和内存 · `monitor` |
| 41 |  | 插电常亮、电池 15 分钟熄屏 · `power` |
| 42 |  | Timeshift · `timeshift` |
| 43 |  | rclone · `rclone` |
| 44 |  | Codex 和 Claude 本地会话备份 · `backup` |
| 45 | 终端与游戏 | tmux · `tmux` |
| 46 |  | btop、温度、硬盘与网络工具 · `diagnostics` |
| 47 |  | Steam 原生版 · `steam` |
| 48 |  | MangoHud、Vulkan 与 Mesa 工具 · `gaming` |
| 49 | 个人快捷工具 | 隐私剪贴板 · X11 · `clipboard` |
| 50 |  | Bash 彩色提示符与 F8 历史搜索 · `history` |
| 51 | 远程与 AI | 网易 UU 远程 · `uuyc` |
| 52 |  | DeepSeek Harness · `deepseek` |

</details>

已经下载项目时，直接在项目目录中使用以下命令。

```bash
# 打开多选菜单
./setup.py --menu --apply

# 只安装 Docker 管理中心及依赖
./setup.py --only portainer --apply

# 默认开发环境加上常用工具
./setup.py --add go node portainer dbeaver redisinsight localsend --apply
```

## 下载后离线查看脚本

如需保留代码，可下载 [v0.4.0 源码压缩包](https://github.com/guoyi248/ubuntu-dev-setup/archive/refs/tags/v0.4.0.zip)。解压后在项目目录打开终端。下面第一条仅预览，第二条会在选择并确认后执行安装。下载安装包依然需要联网。

```bash
/usr/bin/python3 setup.py --menu
/usr/bin/python3 setup.py --menu --apply
```

## 默认组合与常用模块

| 模块 | 默认 | 具体操作 |
|---|---|---|
| `base` | ✓ | Git、Git LFS、编译工具、curl、wget、rsync、jq、ripgrep、htop、解压工具 |
| `dev` | ✓ | OpenJDK 21、Maven、Ubuntu 自带 Python 3、venv、pip、pipx |
| `desktop` | ✓ | 中文字体、IBus 拼音、Flameshot、KeePassXC、GNOME 系统监视器。显示所有进程，尝试添加 Ctrl + Shift + Esc 快捷键 |
| `code` | ✓ | VS Code 和 17 个扩展，覆盖简体中文、Java、Python、Ruff、Maven、Gradle、容器、YAML 和前端工具 |
| `idea`、`pycharm` | ✓ | 复用命令行能找到的编辑器，缺少时使用 JetBrains 官方 Snap |
| `plugins` | 可选 | 为已有的 JetBrains IDE 安装 .ignore、String Manipulation、.env files support，IDEA 另装 Maven Helper 和 CheckStyle-IDEA |
| `monitor` | 可选 | 在顶栏展示 CPU 和内存占用，可点击打开系统监视器 |
| `power` | 可选 | 插电不自动熄屏、不调暗、不因空闲挂起，电池空闲 15 分钟熄屏，保留原有电池挂起设置 |
| `docker` | 可选 | 从 Ubuntu 安装 Docker Engine 和 Compose v2 和 Buildx，启用服务。发现已有 Docker 命令、配置或数据则跳过 |

多个模块可以独立选装。`dev` 组合等于 `java python`，`desktop` 组合等于 `gnome flameshot keepassxc`。

三个编辑器缺失时用 Snap 的 **classic** 模式安装，具有传统桌面应用的文件访问权限。请先核对 [VS Code](https://snapcraft.io/code)、[IntelliJ IDEA](https://snapcraft.io/intellij-idea) 和 [PyCharm](https://snapcraft.io/pycharm) 的发布者与使用条款。工具不会激活商业功能，也不附带授权文件、代理订阅、账号或聊天内容。

## 常用组合

以下命令在项目根目录运行。默认只预览，所有安装示例都显式加上了 `--apply`。

```bash
# 只装编译工具、Java 和 Python
./setup.py --only base dev --apply

# 默认整套 + Docker + 常驻资源显示 + 电源切换
./setup.py --add docker monitor power --apply

# 先退出 IDEA 和 PyCharm，单独补装插件
./setup.py --only plugins --apply

# 指定从厂商官网下载并核实过的 Linux deb。每个文件单独传一次 --deb
./setup.py --only base --deb "$HOME/Downloads/软件名.deb" --apply
```

**使用 power 模块后，插电时离开电脑请按 Super + L 锁屏。** 保留手动锁屏、合盖和原有密码验证。若电池原来空闲 15 分钟挂起，熄屏时仍会挂起，下载可能暂停。

## 装好以后

- [开发工具、中文输入法、Git、代理和常用软件](docs/desktop.md)
- [数据盘、聊天目录、自动备份和 Docker 数据](docs/storage.md)
- [检查运行状态、恢复桌面设置与常见问题](docs/recovery.md)

程序遇到失败会停止，已完成的安装会保留。修复网络、软件源或权限后，可以用 `--only` 重跑需要的模块。桌面设置保存首次快照。自动化部分不会分区、修改 PAM、接管浏览器书签或搬迁运行中的数据库。

## 验证

```bash
/usr/bin/python3 -m unittest discover -s tests -v
./setup.py --add docker monitor power plugins
```

测试在临时目录和模拟环境中检查命令计划、目录冲突、配置保护、快照恢复和备份范围，也覆盖选装、取消、下载校验及 ZIP 解包。软件版本跟随上游软件源，安装前建议先在一台新建虚拟机上试用。
