# Syncthing：从零开始

这份指南只装一次。目标是让 `files` 和 `inbox` 在中枢、MacBook 和办公室设备之间同步；`dev` 不走 Syncthing。

## 它是什么

Syncthing 是点对点的文件夹同步。设备之间直接交换文件，不经过云盘。中枢常开，笔记本上线时同步；离线时改动排队，等上线再传。

它不是备份。删除会同步到所有设备。备份靠 restic，见 `restic.md`。

## 先决定同步什么

| 内容 | 同步 | 路径 |
| --- | --- | --- |
| `files` | 是 | 中枢 `H:\hub\files`，MacBook `~/files` |
| `inbox` | 是 | 中枢 `H:\hub\inbox`，MacBook `~/inbox` |
| `dev` | 否 | 走 Git |
| `archive`、`private` | 否 | 只在中枢，SMB 访问（见 `smb.md`） |
| `Zotero` | 否 | Zotero 数据同步；数据库放进 Syncthing 会损坏 |
| `data` | 否 | 只在中枢 |

办公室设备可以只同步 `files` 的工作子目录，用忽略规则排除 `personal/`。

## 安装

### 中枢 Windows

1. 从 [syncthing.net](https://syncthing.net/downloads/) 下载 Windows 版，解压。
2. 运行 `syncthing.exe`。浏览器打开 `http://127.0.0.1:8384`。
3. 让它开机启动。可以用任务计划程序，或者用 SyncTrayzor（第三方托盘工具）。
4. 电源设置里关掉睡眠，或至少允许网络唤醒。中枢睡着时同步会停。

### MacBook

```bash
brew install syncthing
brew services start syncthing
```

打开 `http://127.0.0.1:8384`。也可以用官方安装包或菜单栏客户端。

### Linux

用发行版的包，例如：

```bash
sudo apt install syncthing
systemctl --user enable --now syncthing
```

不同发行版的用户服务名可能不同，以包说明为准。装完打开 `http://127.0.0.1:8384`。

### 先设一个 GUI 密码

Actions → Settings → GUI → 设置用户名和密码。监听地址保持 `127.0.0.1:8384`，不要直接暴露到公网。

## 第一次连接

1. 在中枢的 Web UI 里，Actions → Show ID，复制 Device ID。
2. 在 MacBook 的 Web UI 里，Actions → Add Remote Device，粘贴中枢 ID，名字写 `hub`。
3. 在中枢的 Web UI 里，会看到 MacBook 的连接请求，接受。如果没看到，反过来在 MacBook 复制 ID，在中枢添加。
4. 两边都显示 Connected，才算成功。

## 建两个文件夹

先建 `inbox`，测试通过后再建 `files`。

### inbox

1. 中枢：Add Folder。Folder ID 写 `inbox`，Path 写 `H:\hub\inbox`。
2. 在 Sharing 标签里勾选 MacBook。保存。
3. MacBook：会弹出“hub 想共享 inbox”，接受，路径设为 `~/inbox`。
4. 两边都显示 Up to Date。

第一次同步时，让中枢的文件夹为空，MacBook 作为源。两边都有文件时，Syncthing 会合并，同名不同内容会产生冲突。

### files

1. 中枢：Add Folder。Folder ID 写 `files`，Path 写 `H:\hub\files`。
2. Sharing 里勾选 MacBook。
3. MacBook 接受，路径设为 `~/files`。
4. 等第一次同步完成。`~/files` 现在是 751 MB，第一次会久一点。

Folder ID 建好后不要改。改了等于换了一个文件夹。

## 忽略文件

每个设备的每个文件夹都有自己的忽略规则。在 Web UI 里打开文件夹 → Edit → Ignore Patterns，或者直接编辑文件夹根目录的 `.stignore`。

所有设备都加：

```
.DS_Store
Thumbs.db
desktop.ini
~$*
.~lock.*#
*.tmp
```

办公室设备再加：

```
personal/
```

如果办公室只需要参考书，也可以加 `reference/` 之外的其他目录。被忽略的文件不会同步到这台设备，也不会在其他设备上被删除。

## 版本与冲突

### 版本

在中枢的 `files` 文件夹 → Edit → File Versioning → 选 Staggered。保留 5 个版本，清理周期 30 天。版本放在 `.stversions`，不参与同步。

版本不是备份。restic 仍然要跑。

### 冲突

Syncthing 发现两边同时改了同一个文件，会生成：

```
文件名.sync-conflict-20261117-101500-ABCDEF.ext
```

不要静默删除。把它移到 `~/inbox`，文件名加 `conflict-`，周五和最新 journal 对照，保留正确的一份，再删另一份。

## 选择性同步

Syncthing 没有“只同步这个子目录里的几个文件”的开关。选择性同步靠忽略规则，或者把子目录拆成单独的文件夹共享。

办公室设备最简单的做法是共享 `files`，在 `.stignore` 里排除 `personal/`。如果只需要 `reference`，再单独建一个 `files-reference` 文件夹共享，路径指向 `~/files/reference`。

## 远程连接

中枢在家里，笔记本在办公室或外面。Syncthing 默认用全球发现和中继，通常能用，但可能慢。

更稳的做法是装 Tailscale。中枢和笔记本登录同一个 tailnet，Syncthing 会把对方当成本地设备，直接连接。Tailscale 不可用时用 WireGuard。

不要把 8384 端口映射到公网。远程访问用 Tailscale，或 SSH 隧道。

## 测试

1. 在 MacBook 上执行 `echo test > ~/inbox/syncthing-test.txt`。
2. 等几秒，看中枢的 `H:\hub\inbox\syncthing-test.txt`。
3. 在中枢改内容，看 MacBook 是否更新。
4. 在中枢删除，看 MacBook 是否删除；再看 `.stversions` 里有没有旧版本。
5. 确认 `~/dev` 不在 Syncthing 里。

## 常见问题

- **一直 Disconnected**：两边都要在线；检查 Device ID、防火墙、中继。先看 Web UI 的日志。
- **Folder path doesn't exist**：先手动建目录，再在 Web UI 里改路径。
- **Permission denied**：Windows 上 Syncthing 可能以服务账户运行，换成当前用户运行，或修目录权限。
- **Out of Sync**：暂停再恢复，或 Rescan；看 `.stignore` 是否把正在改的文件排除了。
- **删除的文件又回来**：另一台设备还有它。检查所有设备，必要时用版本恢复。
- **大小写冲突**：macOS 不区分大小写，Linux 区分。改名，不要制造只差大小写的文件。
- **第一次同步很慢**：正常。先同步 `inbox`，再同步 `files`；大文件放后面。

## 第一周只做这些

1. 中枢和 MacBook 装好，互相添加设备。
2. 只共享 `inbox`，用测试文件确认双向同步。
3. 再共享 `files`，等第一次同步完成。
4. 两边加 `.stignore`，中枢开 Staggered 版本。
5. 办公室设备第三周再加，先忽略 `personal/`。

## 不要同步的东西

- `dev`：Git 管。Syncthing 碰 `.git` 会产生冲突。
- `Zotero`：官方明确说数据目录放在云同步文件夹会损坏数据库。
- `archive`、`private`：只在中枢，SMB 只读。
- `data`：大文件，只在中枢。
- `.venv`、`node_modules`、`target/`、`.pixi`、`output/`、`scratch/`：可重建，不传。

## 检查清单

- [ ] 中枢开机启动 Syncthing，关掉睡眠
- [ ] GUI 设了密码，8384 没有暴露到公网
- [ ] 设备 ID 互换，两边 Connected
- [ ] `inbox` 共享，测试文件双向通过
- [ ] `files` 共享，第一次同步完成
- [ ] 每台设备有 `.stignore`
- [ ] 中枢开了 Staggered 版本
- [ ] 不在同一局域网时用 Tailscale
- [ ] restic 备份包含 `files` 和 `inbox`
- [ ] `dev`、`Zotero`、`archive`、`private` 不在 Syncthing 里
