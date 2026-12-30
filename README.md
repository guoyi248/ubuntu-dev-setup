# Ubuntu 开荒工具 · ubuntu-dev-setup

**Ubuntu 24.04 LTS · GNOME · x86_64** 的中文选装工具。52 个选项覆盖开发、办公、容器、数据库客户端、AI、游戏和桌面设置。**新系统无需预装 Git、curl 或 pip。**

[打开下载页](https://guoyi248.github.io/ubuntu-dev-setup/) · [下载单文件版 go.pyz](https://guoyi248.github.io/ubuntu-dev-setup/go.pyz) · [GitHub 备用下载](https://github.com/guoyi248/ubuntu-dev-setup/releases/download/v0.5.0/go.pyz) · [查看全部 52 项](#选装菜单)

## 一条命令打开菜单

按 **Ctrl + Alt + T** 打开 Ubuntu 的 Bash 终端，以普通用户运行。请先确认信任[启动脚本](site/launch.sh)和[安装代码](setup.py)。不要在整条命令前加 `sudo`。

```bash
sh <(wget -O- https://guoyi248.github.io/ubuntu-dev-setup/i)
```

1. 输入编号并回车，例如 `1 2 6` 选 QQ、微信和 Apifox，`51 52` 选网易 UU 远程和 DeepSeek Harness。
2. 核对软件、依赖和权限提示。输入 `y` 并回车才开始安装，直接回车取消。需要管理员权限时再在本机输入密码。
3. 仅查看计划时，在命令末尾加 ` --preview`。在线命令只从本仓库的 GitHub Pages 请求一次，启动菜单无需再访问 GitHub Raw 或源码下载站。

## 国内直连和离线打开

**有了单文件版就能离线打开菜单和预览。实际安装能否直连取决于所选软件和当前网络。** 工具沿用本机的网络配置，不切换系统软件源或代理。

没有 wget、命令太长或 GitHub Pages 连接超时时，下载 [go.pyz](https://github.com/guoyi248/ubuntu-dev-setup/releases/download/v0.5.0/go.pyz)。也可以从能联网的电脑用 U 盘带过去。在文件所在文件夹空白处右键选择「在终端打开」，输入下面这条短命令。

```bash
python3 go.pyz
```

只想测网络时运行 `python3 go.pyz --check`。它会请求 19 个厂商下载入口，只读取响应头和首字节，不安装软件。结果只反映当前网络，启用了代理或 TUN 时也会受其影响。**可连接不代表整个文件能下完或校验通过。**

| 要安装的内容 | 还需要什么网络条件 |
|---|---|
| Git、Java、Python、Go、Docker 引擎等 | 本机 APT 软件源能更新并下载所需依赖 |
| QQ、微信、百度网盘、腾讯会议、UU 远程、DeepSeek Harness 等 | 厂商下载地址可访问，或提前备好匹配的安装包。WPS 和 ChatGPT 可能返回 403 |
| LocalSend、Clash Verge Rev | 需要 GitHub Releases 或匹配的本地安装包 |
| VS Code、IDEA、PyCharm 及插件 | 按需访问 Snap 商店、VS Code 或 JetBrains 插件市场 |
| Portainer、Codex CLI | 分别依赖 Docker 镜像仓库和 npm 仓库 |

`--check` 不检测 APT、Snap、插件市场、Docker 镜像或 npm。遇到失败时可以先去掉异常项，单独安装其他软件。

**提前备包**　把[清单](extras/apps.py)中对应版本的原始文件放到 `go.pyz` 同级的 `packages/` 文件夹，直接运行 `python3 go.pyz`。19 项厂商安装包均支持，Apifox 保留原 ZIP，DeepSeek Harness 保留 AppImage。文件名不限，大小和 SHA-256 都匹配才复用，否则尝试官方地址。APT 仍会联网处理依赖。详见[安装与校验](docs/desktop.md#常用软件选装)。

**核对单文件**　从[同一版发布页](https://github.com/guoyi248/ubuntu-dev-setup/releases/tag/v0.5.0)获取 `SHA256SUMS`，与 `go.pyz` 放在一起执行 `sha256sum -c SHA256SUMS`。只使用可信来源的文件和校验值。

## 选装菜单

编号可以用空格、逗号或连续区间组合，也可以输入模块名。

| 想做什么 | 在菜单输入 |
|---|---|
| QQ、微信、Apifox | `1 2 6` |
| Git、Java、Python、Node.js、Go、三个编辑器和 Docker 管理中心 | `7-14 17` |
| 三个编辑器和常用插件 | `12-15` |
| Docker、Portainer 和三个数据库客户端 | `16-20` |
| LibreOffice 中文套件、PDF、影音与局域网传文件 | `22-27` |
| Steam 和性能监测工具 | `47 48` |
| 网易 UU 远程和 DeepSeek Harness | `51 52` |
| 默认开发环境，再加 Docker 管理中心 | `d 17` |

`a` 仍选旧版的 1–6 项。`d` 包括 7–9、12–14、28、29、39。也可输入模块名，例如 `java python idea pycharm portainer`。重复选择会合并。多项组合可能需要数 GB 的流量与磁盘空间。

**安装前请留意**

- **17 · Portainer CE** 自动加入 Docker 检查。新部署的面板可控制本机 Docker，安装后请立即在「Docker 管理中心」创建管理员。详见[本机面板与权限](docs/storage.md#docker-管理中心)。
- **21 / 35 · WPS 和 ChatGPT** 部分网络下厂商会要求浏览器下载。工具可核对本地的对应版本安装包。**03 · 百度网盘** 该版本官方桌面启动器带 `--no-sandbox`。请阅读[下载与沙箱说明](docs/desktop.md#常用软件选装)。
- **41 · 电源** 插电时不因空闲锁屏，离开请按 Super + L。**44 · 会话备份** 会创建用户私有的本机未加密归档。**49 · 剪贴板** 仅支持 X11，按快捷键启动。**50 · F8** 先备份再追加 Bash 配置。
- **51 · UU 远程** 的官方 deb 会启用并启动后台服务。**52 · DeepSeek Harness** 是候选版 AppImage，厂商启动器在系统禁止用户命名空间时可能关闭应用内沙箱。请阅读[两款应用的安装说明](docs/desktop.md#uu-远程和-deepseek-harness)。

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

如需保留代码，可下载 [v0.5.0 源码压缩包](https://github.com/guoyi248/ubuntu-dev-setup/archive/refs/tags/v0.5.0.zip)。解压后在项目目录打开终端。下面第一条仅预览，第二条会在选择并确认后执行安装。下载安装包依然需要联网。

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

测试在临时目录和模拟环境中检查命令计划、目录冲突、配置保护、快照恢复和备份范围，也覆盖选装、取消、离线启动、网络探测、下载校验及 ZIP 解包。APT 和商店软件随上游更新，清单中的厂商包锁定具体版本。

维护者可用 `/usr/bin/python3 build.py` 在 `dist/` 生成下载页、单文件版、校验文件和在线启动脚本。打包只包含运行所需的源码，脚本内嵌同一份 `go.pyz`。原有的 [go.py](go.py) 在线入口继续支持旧命令。
