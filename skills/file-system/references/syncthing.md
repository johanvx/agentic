# Syncthing：同步指南

Syncthing 是点对点文件夹同步工具，不经过第三方云盘。它只负责 `~/files` 和 `~/inbox`（以及可选的**个人端到端加密容器密文目录**）。

**红线：Syncthing 不是备份，删除会同步到所有设备。备份靠 restic（见 `references/restic.md`）。**

## 同步矩阵

| 内容 | 是否进 Syncthing | 说明 |
| --- | --- | --- |
| `~/files` | 是 | 中枢与个人主力机全量；办公机用 `.stignore` 排除 `personal/` |
| `~/inbox` | 是 | 小目录，快速同步 |
| `~/dev`（含 `.git` 与 `labs/`） | **否** | 正式项目走 Git；同步 `.git` 极易损坏仓库 |
| `~/Zotero` | **否** | SQLite 数据库进同步会损坏；走 Zotero 官方数据同步 + restic |
| `~/private`（明文） | **否** | 见 `references/storage-and-vault.md`（若需个人多机同步，只同步 Cryptomator 加密后的独立密文文件夹，且**绝不共享给办公机**） |
| `archive/`、`data/` | **否** | 冷存储留中枢与移动硬盘，设备间通过 `~/files/_catalog/` 同步热索引 |

## 安装与基础配置

- **macOS**：`brew install syncthing && brew services start syncthing`
- **Linux**：`sudo apt install syncthing && systemctl --user enable --now syncthing`
- **Windows**：从 [syncthing.net](https://syncthing.net/downloads/) 下载安装，设为开机自启并关闭休眠。
- 打开 `http://127.0.0.1:8384`，第一时间在 **Actions → Settings → GUI** 设置用户名与密码；保持仅监听 `127.0.0.1:8384`，**绝不暴露 8384 到公网**。

## 建立共享（先 `inbox`，再 `files`）

1. 在设备间互换 Device ID，确认状态均为 **Connected**。
2. 先建 `inbox`（Folder ID 固定 `inbox`），第一次同步时让目标侧目录为空，避免同名冲突；用测试文件确认双向正常。
3. 再建 `files`（Folder ID 固定 `files`），等待首次同步完成。Folder ID 建好后不要改。

## 忽略规则（`.stignore`）

所有设备的 `files` 与 `inbox` 均配置：

```text
.DS_Store
Thumbs.db
desktop.ini
~$*
.~lock.*#
*.tmp
```

办公设备的 `files/.stignore` 额外加入：

```text
personal/
```

## 版本保护与冲突处理

- **开启版本保护**：`~/files` 存放文档、课程包与低频修订的活文档，务必在中枢与主力机的 `files` 文件夹开启 **Staggered File Versioning**（保留 30 天，版本存 `.stversions/`，不参与同步）。
- **冲突处理**：Syncthing 生成 `*.sync-conflict-*` 时，`fs.py doctor` 和 `fs.py leave` 会同时扫描 `~/files` 与 `~/inbox`（自动忽略 `.stversions/`）并报警。不要静默删除——比对内容保留正确版本后再删冲突副本。

## 跨网连接

同一局域网自动直连；跨网建议搭配 **Tailscale**（不可用时用 WireGuard），Syncthing 会走点对点隧道而无需公网端口映射。

## 快速验收

- [ ] GUI 已设密码，未暴露公网
- [ ] `inbox` 与 `files` 均显示 Up to Date
- [ ] 已配置 `.stignore`，办公机已排除 `personal/`
- [ ] `files` 已开启 Staggered Versioning
- [ ] 确认 `~/dev`、`~/Zotero`、明文 `~/private` 不在 Syncthing 中
