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

## 国内常用软件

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
