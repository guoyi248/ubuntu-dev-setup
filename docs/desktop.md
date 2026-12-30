# 开发桌面与常用软件

## 第一轮检查

```bash
git --version
java -version
javac -version
mvn -version
python3 --version
code --list-extensions
```

如果同时装有多个 JDK，请在 IDEA 的项目结构中为当前项目选择 JDK 21。Maven 使用 Ubuntu 仓库中的版本。项目要求特定版本时优先使用项目附带的 Maven Wrapper。Python 项目建议各建一个独立环境，再在 PyCharm 或 VS Code 中选择它。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip --version
```

## 中文与输入法

- **VS Code** 安装简体中文语言包。仅在 `~/.vscode/argv.json` 不存在时写入语言偏好。若仍是英文，按 Ctrl + Shift + P，选择 Configure Display Language，再选简体中文并重启。
- **IDEA / PyCharm** 在 Settings 里搜索 Language and Region，选择简体中文并按提示重启。首次启动完成后关闭两个 IDE，运行 `./setup.py --only plugins --apply`。插件来自 [JetBrains Marketplace](https://www.jetbrains.com/help/idea/install-plugins-from-the-command-line.html)，兼容性取决于 IDE 版本。
- **系统输入法** 注销后重新登录，在设置的键盘页添加中文智能拼音输入源。用 Super + Space 切换。系统默认显示语言保持原样。

## Git 和代理

以下两条在自己的项目目录执行。填自己的 GitHub 用户名与 GitHub 邮箱设置页给出的隐私邮箱地址，只更改当前仓库。

```bash
git config --local user.name "你的用户名"
git config --local user.email "你的隐私邮箱"
```

若本机已有 HTTP 代理，可在当前终端按需设置。把示例端口替换为客户端实际 HTTP 端口。不要把含密码或订阅参数的 URL 存进 Git。sudo、Snap、Docker 服务和图形应用有各自的代理设置。

```bash
export http_proxy=http://127.0.0.1:7890
export https_proxy="$http_proxy"
export no_proxy=localhost,127.0.0.1,::1
# 仅在需要取消刚才设置时运行
# unset http_proxy https_proxy no_proxy
```

IDEA 和 PyCharm 在 Settings 中搜索 HTTP Proxy，选择本机已有代理。VS Code 可以从上述终端启动。遇到证书错误先检查时间、证书和代理，保留 TLS 证书校验。

## 常用软件选装

`./setup.py --menu --apply` 打开 52 项菜单，支持编号、区间和模块名。`a` 仅选择最初的 1 至 6 项。`d` 选择默认开发环境。只想预览时执行 `./setup.py --menu`。通过 `--only` 点名安装时无需菜单确认。通过 `--add` 可以和开发环境一起安装。

以下说明针对第三方 deb。Ubuntu 软件源、Snap、npm 和 Docker 镜像各自处理下载。

1. 工具通过 dpkg 及 `~/Applications` 下已知路径检查现有安装，已检测到的应用不会升级或重新安装。其他位置的手动安装、Snap 或 Flatpak 可能无法识别。
2. 单文件版优先检查 `go.pyz` 旁的 `packages/` 文件夹。源码版可以运行 `./setup.py --menu --apply --packages ./packages`。仅匹配该目录第一层、大小和 SHA-256 都符合清单的常规文件，跳过符号链接，无需改名。缺少匹配包时从厂商 HTTPS 地址下载到用户临时目录，支持本次运行内重试和断点续传。QQ 使用腾讯 CDN 同构建号的 Linux 包。Apifox 需要原始 ZIP，先校验压缩包，再提取唯一的 deb。
3. 对照[应用清单](../extras/apps.py)验证每个 deb 的 SHA-256、包名、版本和 amd64 架构。校验值取自此版本核验的文件或厂商 APT 仓库元数据，用于发现文件变更。仓库没有托管或重新打包厂商软件。
4. 全部所选包通过后交给 APT 处理依赖和安装。请先确认接受相应厂商的使用条款和安装权限。应用由厂商维护，安装脚本可能获得管理员权限。工具不会自动打开应用、登录账号或搬迁聊天记录。

**WPS 和 ChatGPT** 的直链可能返回 403。遇到限制时工具会先在当前用户的 Downloads 和 下载 目录中查找同版本安装包，仅使用大小和 SHA-256 均与清单一致的文件。没有找到时，在交互终端按提示从 [WPS Linux 官网](https://linux.wps.cn/) 或 [ChatGPT 下载页](https://chatgpt.com/download/) 获取对应版本，再粘贴 deb 的完整路径。无法取得匹配版本时请取消并去掉该项后重试。

**数据库和 AI** 选项 18–20 安装图形客户端，不创建数据库服务。Redis Insight 使用 [官方 Snap](https://snapcraft.io/redisinsight)。Codex CLI 使用当前用户的 npm 前缀 `~/.local`，缺少 npm 时检查 Node.js。可重新登录后查看 `codex --version`。账号和 API 密钥由使用者自行设置。Clash Verge Rev 只安装客户端，不提供订阅或改写代理。

**Steam** 需要 Ubuntu multiverse 组件，安装时会启用 i386 架构并使用 APT。检测到 Steam Snap 时会停止，避免两个版本的游戏库混用。首次登录、Proton 选择、游戏库位置、显卡驱动和性能叠加层配置由使用者决定。游戏内可按需设置启动选项 `mangohud %command%`。

如果上游替换了同名文件或链接失效，工具会在本次安装开始前停止。请查看仓库更新，或暂时去掉该应用重试。保留完整校验，避免把错误页面或未经核实的新文件交给 APT。

**百度网盘 8.11.2** 的官方 deb 中，桌面启动项带有 `--no-sandbox`，这会关闭应用内的 Chromium 沙箱。工具会在确认前提示，沿用厂商启动方式，不修改全局 AppArmor、内核设置或已有独立沙箱配置。对沙箱有要求时请暂不选装。网盘下载位置由本人在应用内选择。

## UU 远程和 DeepSeek Harness

在菜单中输入 `51 52`，或在项目目录运行 `./setup.py --only uuyc deepseek --apply`。这两项均需主动选择，已有的前 50 项编号保持不变。

**51 · 网易 UU 远程** 使用[网易安装脚本](https://uuyc.163.com/install.sh)公布的 HTTPS 下载入口，校验 Linux amd64 安装包 `uuyc 4.53.0.8311-1` 后交给 APT。安装器不会执行远程 Shell 脚本。官方 deb 的安装步骤会启动并启用 `uuyc.socket` 和 `uuyc.service`。请只在自己有权管理的设备上使用。登录、设备绑定和远控授权由本人操作，工具不会设置访问密码或修改防火墙。

**52 · DeepSeek Harness** 下载 [DeepSeek 官方 Linux AppImage](https://download.deepseek.com/desktop/dsh-latest-linux-x64.AppImage)，本版核对的是 `0.4.0-rc.2`。安装器通过 Ubuntu 软件源补齐 `libfuse2t64` 和 `squashfs-tools`，把程序和图标放进 `~/Applications/DeepSeek/`，并在 `~/.local/share/applications/` 创建桌面入口。启动时请从应用菜单搜索 DeepSeek Harness。安装过程不会启动应用、登录账户或配置 API 密钥。

这个版本的官方 AppRun 会检查用户命名空间是否可用，检查失败时可能自动附加 `--no-sandbox`。本工具不调整 AppArmor、内核或系统沙箱设置。如果需要强制使用应用内沙箱，建议先跳过该选项。

两款软件均固定安装包大小与 SHA-256。上游若更新同一个下载地址的内容，校验会阻止安装。请先查看仓库是否发布了新版。检测到已有 UU 包或常见位置的 DeepSeek 启动项、AppImage 时，会保留原安装。

## 厂商下载页与本地安装包

按需从厂商选择 Linux x86_64 版本。仓库不代管安装包，AppImage、压缩包与厂商安装器请按对应说明操作。对于受信任的 deb，可以把文件拖进终端填到 `--deb` 后面。deb 安装时可能执行管理员脚本。

| 用途 | 官网 |
|---|---|
| 通讯与会议 | [QQ](https://im.qq.com/linuxqq/index.shtml) · [微信](https://linux.weixin.qq.com/) · [腾讯会议](https://meeting.tencent.com/download/) |
| API 与远程管理 | [Apifox](https://apifox.com/) · [FinalShell](https://www.hostbuf.com/) |
| 文件和办公 | [百度网盘](https://pan.baidu.com/download) · [WPS](https://linux.wps.cn/) · [LocalSend](https://localsend.org/) |
| 浏览器 | [Chrome](https://www.google.com/chrome/) · [Edge](https://www.microsoft.com/edge/download) |

百度网盘请在应用的下载设置中选择已挂载的数据盘目录。使用厂商提供的沙箱组件，避免依赖另一款应用的文件。若启动异常，保留错误日志，逐项核对软件版本、依赖和系统限制。不要全局关闭沙箱。

## 需要本人处理的配置

- 浏览器第一次导入书签前先导出 HTML 备份。若想去掉一层目录，在书签管理器中全选子项，移动到书签栏，核对后再处理空文件夹。
- 生物识别、sudo 与登录验证依赖具体硬件和恢复手段。安装工具保留系统验证配置，普通摄像头也不会被自动启用。
- 账户登录、指纹或人脸录入、凭据管理器、剪贴板历史和代理订阅由使用者自行决定。仓库不会采集这些数据。


## 桌面快捷工具

| 选项 | 快捷键 | 行为 |
|---|---|---|
| 28 · Flameshot | Ctrl + Alt + S | 在 GNOME 注册截图标注快捷键。Wayland 可能需要桌面截图权限 |
| 39 · 系统监视器 | Ctrl + Shift + Esc | 打开系统监视器，默认显示所有进程 |
| 49 · 隐私剪贴板 | Ctrl + Alt + V | 仅限 X11。第一次按键启动记录，后续按键查看最近 20 条文本，10 分钟过期，锁屏清空 |
| 50 · Bash 工具 | F8 | 重新打开 Bash 后搜索最近的本机历史命令。选中只填入编辑行，确认后再执行 |

已有相同自定义快捷键时保留原设置。隐私剪贴板不随登录启动，关闭窗口后仍在内存中记录，点「退出记录」才停止。剪贴板和历史搜索的敏感内容过滤都可能漏掉凭据，处理机密信息前请先关闭相关工具。

F8 配置写到 `~/.local/share/ubuntu-dev-setup/`。如果原有 `~/.bashrc`，首次追加前保留一份 `bashrc.before-history`。要停用时，从 `~/.bashrc` 删除引用 `ubuntu-dev-setup/terminal.bash` 的那一行，再打开新终端。其他快捷键可在 GNOME 设置的键盘页移除。
