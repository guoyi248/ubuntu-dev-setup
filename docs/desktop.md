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

`./setup.py --menu --apply` 打开常用软件菜单，支持 1 至 6 的编号、应用名和 `a` 全选。只想预览时执行 `./setup.py --menu`。通过 `--only` 点名安装时无需菜单确认。通过 `--add` 可以和开发环境一起安装。

1. 工具通过 dpkg 及 `~/Applications` 下已知路径检查现有安装，已检测到的应用不会升级或重新安装。其他位置的手动安装、Snap 或 Flatpak 可能无法识别。
2. 从各厂商 HTTPS 地址下载到用户临时目录。下载中断时会在本次运行内重试，支持断点续传的服务器可以从断点继续。QQ 使用腾讯 CDN 同构建号的 Linux 包。Apifox 下载 ZIP，先校验压缩包，再提取唯一的 deb。
3. 对照[应用清单](../extras/apps.py)验证每个 deb 的 SHA-256、包名、版本和 amd64 架构。校验值取自制作此版本时下载的文件，用于发现文件变更。仓库没有托管或重新打包厂商软件。
4. 全部所选包通过后交给 APT 处理依赖和安装。请先确认接受相应厂商的使用条款和安装权限。应用由厂商维护，安装脚本可能获得管理员权限。工具不会自动打开应用、登录账号或搬迁聊天记录。

如果上游替换了同名文件或链接失效，工具会在本次安装开始前停止。请查看仓库更新，或暂时去掉该应用重试。保留完整校验，避免把错误页面或未经核实的新文件交给 APT。

**百度网盘 8.11.2** 的官方 deb 中，桌面启动项带有 `--no-sandbox`，这会关闭应用内的 Chromium 沙箱。工具会在确认前提示，沿用厂商启动方式，不修改全局 AppArmor、内核设置或已有独立沙箱配置。对沙箱有要求时请暂不选装。网盘下载位置由本人在应用内选择。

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
