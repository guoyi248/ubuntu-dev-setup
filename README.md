# Ubuntu 开荒工具 · ubuntu-dev-setup

把新装的 **Ubuntu 24.04 LTS · GNOME · x86_64** 配成 Java 和 Python 开发桌面。可以整套安装，也能只选一个模块。脚本用系统 Python 运行，无需提前安装 pip 包。

## 一条命令，自选常用软件

用普通用户在终端粘贴下面一行。它会下载 v0.2.0 到临时目录，打开六款应用的选装菜单。**只安装所选应用和所需依赖**。这条命令不需要预装 Git。

```bash
d=$(mktemp -d) && wget -q --show-progress -O "$d/setup.tar.gz" https://github.com/guoyi248/ubuntu-dev-setup/archive/refs/tags/v0.2.0.tar.gz && tar -xzf "$d/setup.tar.gz" -C "$d" --strip-components=1 && cd "$d" && /usr/bin/python3 setup.py --menu --apply
```

| 编号 | 软件 | 命令行名称 | 本版校验的版本 | 下载量 |
|---|---|---|---|---|
| 1 | [QQ](https://im.qq.com/linuxqq/index.shtml) | `qq` | 3.2.36-55723 | 190 MB |
| 2 | [微信](https://linux.weixin.qq.com/) | `wechat` | 4.1.13.29 | 232 MB |
| 3 | [百度网盘](https://pan.baidu.com/download) | `baidunetdisk` | 8.11.2 | 266 MB |
| 4 | [腾讯会议](https://meeting.tencent.com/download/) | `wemeet` | 3.26.10.401 | 197 MB |
| 5 | [FinalShell](https://www.hostbuf.com/t/988.html) | `finalshell` | 4.6.4 | 91 MB |
| 6 | [Apifox](https://apifox.com/) | `apifox` | 2.8.59 | 158 MB |

- 输入 `1 2 6` 选择 QQ、微信和 Apifox，也可以用逗号分隔。输入 `a` 全选，直接回车取消。
- 先看待下载清单和总大小，再输入 `y` 确认。安装时按提示输入本机 sudo 密码。删掉命令最后的 `--apply` 可以只预览。
- 已检测到的应用会跳过。全部六款约 1.13 GB，临时解包、软件依赖和安装还需要额外空间。
- **百度网盘** 当前官方 deb 的桌面启动项使用 `--no-sandbox`。请先阅读[安装来源与沙箱提示](docs/desktop.md#常用软件选装)，再决定是否选装。

已在项目目录的用户，直接执行以下任意一条即可。

```bash
# 打开多选菜单
./setup.py --menu --apply

# 只装微信和腾讯会议
./setup.py --only wechat wemeet --apply

# 一次安装默认开发环境，额外加上 QQ、FinalShell、Apifox
./setup.py --add qq finalshell apifox --apply
```

## 一条命令安装默认开发环境

在本机桌面打开终端，用普通用户粘贴下面一行。命令会下载 v0.2.0 到新的临时目录，显示目录位置，然后安装默认模块。上面的六款常用软件均需主动选择。安装软件时会提示输入本机 sudo 密码，IDE 首次启动时可能要求确认条款。

```bash
d=$(mktemp -d) && echo "$d" && wget -q --show-progress -O "$d/setup.tar.gz" https://github.com/guoyi248/ubuntu-dev-setup/archive/refs/tags/v0.2.0.tar.gz && tar -xzf "$d/setup.tar.gz" -C "$d" --strip-components=1 && cd "$d" && /usr/bin/python3 setup.py --apply
```

**想先检查改动**，删掉最后的 `--apply` 即可预览。已安装 Git 的用户也可以把代码留在本机，便于按需重跑。

```bash
git clone --branch v0.2.0 --depth 1 https://github.com/guoyi248/ubuntu-dev-setup.git
cd ubuntu-dev-setup
/usr/bin/python3 setup.py
/usr/bin/python3 setup.py --apply
```

## 安装内容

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
| `docker` | 可选 | 从 Ubuntu 安装 Docker Engine 和 Compose v2，启用服务。发现已有 Docker 命令、配置或数据则跳过 |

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
