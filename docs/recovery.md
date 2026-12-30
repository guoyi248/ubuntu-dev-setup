# 检查和恢复

## 桌面

```bash
gsettings get org.gnome.gnome-system-monitor show-whose-processes
systemctl --user status ubuntu-dev-display.service
systemctl --user status ubuntu-dev-monitor.service
gsettings get org.gnome.desktop.session idle-delay
```

仅在选择对应模块后才会出现相关服务。电源模块使用 UPower 事件，接电时应显示 `uint32 0`，拔电时应显示 `uint32 900`。是否立即熄屏还受播放视频、演示模式等应用请求的影响。顶栏监视器需要 GNOME AppIndicator 扩展已启用，安装扩展后可能需要重新登录。

### 恢复原值

只运行自己曾安装的模块对应的命令。首次设置保存在 `~/.local/state/ubuntu-dev-setup/`。恢复前请检查快照，尤其是在安装后又修改过快捷键的情况下。恢复桌面模块会把自定义快捷键列表还原到首次安装时的状态。

```bash
/usr/bin/python3 extras/desktop.py desktop --restore
/usr/bin/python3 extras/desktop.py power --restore
systemctl --user disable --now ubuntu-dev-monitor.service
/usr/bin/python3 extras/backup.py disable
```

这些操作保留已安装的软件、备份归档和个人文件。如需卸载软件，请在 Ubuntu 应用中心检查安装来源，按需卸载。避免批量删除本来就在使用的依赖。

## 常见情况

| 现象 | 建议 |
|---|---|
| apt-get 提示锁被占用 | 等系统更新结束，再次执行。保留锁文件 |
| 找不到软件包 | 检查 Ubuntu 版本、软件源、Universe 组件和网络后重试 |
| Snap 下载失败 | 用 `snap changes` 查看任务，检查网络、系统时间和磁盘空间 |
| 已安装 IDE 仍提示要下载 | 检查命令行能否找到 `code`、`idea`、`intellij-idea` 或 `pycharm`，也可以用 `--only` 排除已装模块 |
| 插件下载失败 | 先完成 IDE 首次启动，关闭 IDE，检查联网与插件兼容性，单独重跑插件模块 |
| GNOME 设置没有变化 | 请在当前用户本机桌面终端执行，检查 dconf 是否被管理员锁定 |
| 备份无法写入 | 查看挂载点、硬盘余量及 `journalctl --user -u ubuntu-dev-chat-backup.service` |
| 只想预览 | 不加 `--apply` 运行主程序。备份和恢复工具有单独的显式子命令 |
