# restic：多移动硬盘备份与恢复

restic 是端到端加密、去重、快照式备份工具。**密码丢了，备份就打不开**——密码存入 `pass` 并保留一份纸质离线副本。

本方案面向**多块移动硬盘 + 出差随身盘**的现实工作流（无需订阅云服务即可达到稳健的多介质冗余）；文末保留可选加密云端扩展，未来随时可无痛加装。

## 多盘分工策略

| 介质 | 角色 | 存放内容 |
| --- | --- | --- |
| **本地工作盘**（主力机 / 中枢内置盘） | 活跃副本 | `~/dev`、`~/files`、`~/inbox`、`~/Zotero` |
| **1 号外置盘（常驻盘）** | 中枢日常自动备份 + 冷存储主盘 | `backups/restic/hub`、`backups/restic/private`、`archive/`、`data/` |
| **2 号外置盘（随身/异地盘）** | 异地冗余 + 出差离线工作盘 | `restic copy` 同步来的备份副本 + 加密 `private` + 随身所需 `archive/` 与 `data/` |

> 出差时携带已加密（APFS 加密 / BitLocker / VeraCrypt）的 2 号盘，无需远程连家里电脑也能离线读档、归档和查资料；回家后再与 1 号盘互相增量同步。

## 备份范围

| 来源 | 仓库 | 说明 |
| --- | --- | --- |
| `files`、`inbox`、`archive`、不可再生的 `data` | `<drive>/backups/restic/hub` | 主仓库 |
| `private` | `<drive>/backups/restic/private` | **独立仓库 + 独立密码** |
| 主力机 `~/dev`、`~/Zotero` | `<drive>/backups/restic/laptop`（或 SFTP 到中枢盘） | 补齐未推送代码与 Zotero 数据库（`files` 已汇总不重复备） |

## 安装

- **macOS**：`brew install restic`
- **Linux**：`sudo apt install restic`
- **Windows**：下载 `restic.exe` 放入固定目录（例如 `C:\Tools\restic\restic.exe`）并加入 `PATH`，保证手动命令与计划任务使用**同一个路径**。

## 初始化与首次备份

将 `<REPO>` 替换为你的外置盘仓库路径（如 `/Volumes/BackupDrive1/backups/restic/hub` 或 `E:\backups\restic\hub`）：

```bash
# 1. 初始化仓库（强密码存 pass + 纸质副本）
restic init --repo "<REPO>"

# 2. 先 dry-run 检查范围
restic -r "<REPO>" backup ~/files ~/inbox ~/Zotero \
  --exclude-file ~/.restic/excludes.txt --tag laptop --dry-run

# 3. 正式执行并核验快照
restic -r "<REPO>" backup ~/files ~/inbox ~/Zotero \
  --exclude-file ~/.restic/excludes.txt --tag laptop
restic -r "<REPO>" snapshots --last
```

### 排除清单（`~/.restic/excludes.txt`）

```text
**/.stversions
**/scratch
**/output
**/.worktrees
**/.venv
**/node_modules
**/target
**/.pixi
**/_site
**/__pycache__
**/*.tmp
**/~$*
```

## 保留策略、校验与多盘复制

```bash
# 清理过期快照并回收空间（--prune 期间勿中断）
restic -r "<REPO>" forget --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --keep-yearly 3 --prune

# 结构校验与抽样数据校验
restic -r "<REPO>" check
restic -r "<REPO>" check --read-data-subset=5%

# 把 1 号盘快照增量复制到 2 号随身/异地盘（两盘可各自用独立密码）
restic -r "<DRIVE2_REPO>" init --from-repo "<DRIVE1_REPO>" --copy-chunker-params
restic -r "<DRIVE2_REPO>" copy --from-repo "<DRIVE1_REPO>"
restic -r "<DRIVE2_REPO>" check
```

> 使用 `--copy-chunker-params` 初始化第二块盘后，`restic copy` 会保持去重分块一致，后续每次增量同步非常快。

## 定时自动运行与日志检查

- **Windows（中枢）**：把 `RESTIC_REPOSITORY`、`RESTIC_PASSWORD_FILE`（文件仅限当前用户可读）和统一的 `restic.exe` 路径写进 `backup-hub.bat`，通过 Task Scheduler 每日定时执行并将输出追加到 `~/.restic/backup.log`。
- **macOS / Linux**：可用 `launchd` / `systemd --user` 定时跑，或在接上外置盘时手动一键触发脚本。
- 将日志路径填入 `~/.config/file-system/config.json` 的 `restic_log`，`fs.py doctor` 即可自动检查最近一次备份是否超过 48 小时。

## 恢复与季度演练

```bash
restic -r "<REPO>" snapshots
restic -r "<REPO>" ls latest
restic -r "<REPO>" restore latest --target /tmp/restore --include "<path-inside-snapshot>"
```

- **永远先恢复到 `/tmp/restore`（Windows 用 `C:\restore`）核对后再拷回**，绝不直接覆盖原目录。
- 每季度随机恢复一个文档和一个代码仓库，确认可用后删除临时恢复目录。

## 可选未来扩展：加密云端异地副本

当你未来需要全自动无人值守的异地灾备时，restic 原生支持 S3 兼容对象存储（如 Backblaze B2、Cloudflare R2、AWS S3），数据在离开本机前已完成强加密，直接用同样的 `restic copy` 或 `restic backup` 推送到 `s3:https://<endpoint>/<bucket>` 即可，无需改动目录结构或工作流。
