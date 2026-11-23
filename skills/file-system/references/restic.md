# restic：从零开始

restic 是加密、去重、快照式的备份工具。一个仓库保存很多个快照，可以恢复任意一次。它不是同步，不会动源文件。

密码丢了，备份就打不开。密码放 `pass`，再留一份纸质副本。

## 备份什么

| 设备 | 源 | 目标 |
| --- | --- | --- |
| 中枢 | `H:\hub\files`、`H:\hub\inbox`、`H:\hub\archive`、`H:\hub\data` | `E:\backup\restic\hub` |
| 中枢 | `H:\hub\private` | `E:\backup\restic\private`，独立密码 |
| MacBook（可选） | `~/dev`、`~/Zotero` | `sftp:hub:...` |

`files` 已经汇总到中枢，MacBook 不重复备份。`dev` 有 Git 远程；MacBook 备份补的是 Zotero 和未提交的工作。先做中枢，第二周再加 MacBook。

## 安装

- Windows：从 [restic.net](https://restic.net/) 或 GitHub Releases 下载 `restic.exe`，放到 `C:\Users\johan\bin`，加进 PATH。装完运行 `restic version`。
- macOS：`brew install restic`。
- Linux：`sudo apt install restic`。

## 中枢第一个仓库

1. 插上外置盘，确认盘符是 `E:`。建目录 `E:\backup\restic\hub`。
2. 设一个强密码，存进 `pass` 和纸质副本。
3. 初始化：

   ```powershell
   restic init --repo E:\backup\restic\hub
   ```

4. 先 dry-run，看会备份什么：

   ```powershell
   restic -r E:\backup\restic\hub backup H:\hub\files H:\hub\inbox H:\hub\archive --exclude-file C:\Users\johan\.restic\excludes.txt --tag hub --dry-run
   ```

5. 去掉 `--dry-run` 跑第一次。然后看快照：

   ```powershell
   restic -r E:\backup\restic\hub snapshots
   ```

### 排除文件

`C:\Users\johan\.restic\excludes.txt`：

```
**/.stversions
**/scratch
**/output
**/.venv
**/node_modules
**/target
**/.pixi
**/_site
**/__pycache__
**/*.tmp
**/~$*
```

先 dry-run 看效果。某条不生效就改成绝对路径。`data` 视大小决定；只有不可再生的数据才值得占备份盘。

## 保留与检查

```powershell
restic -r E:\backup\restic\hub forget --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --keep-yearly 3 --prune
restic -r E:\backup\restic\hub check
restic -r E:\backup\restic\hub check --read-data-subset=5%
```

`forget` 只删快照记录，`--prune` 才真正回收空间。`--prune` 慢，别中断。

- 每周看 `snapshots --last`。
- 每月 `check` 快检。
- 每季 `check --read-data-subset=5%` 和一次恢复演练。

## 恢复

```powershell
restic -r E:\backup\restic\hub snapshots
restic -r E:\backup\restic\hub ls latest
restic -r E:\backup\restic\hub restore latest --target C:\restore --include "H:\hub\files\..."
```

- 用 `ls` 看实际路径再复制。Windows 路径在 restic 里可能显示成 `H:/...`。
- 先恢复到 `C:\restore`，核对后再拷回。不要直接覆盖原目录。
- 恢复演练：恢复一个 README 和一个代码仓库，打开确认，再删除 `C:\restore`。

## 自动运行

建 `C:\Users\johan\.restic\backup-hub.bat`：

```bat
@echo off
set RESTIC_REPOSITORY=E:\backup\restic\hub
set RESTIC_PASSWORD_FILE=C:\Users\johan\.restic\hub.pass
set RESTIC=C:\Program Files\restic\restic.exe
"%RESTIC%" backup H:\hub\files H:\hub\inbox H:\hub\archive --exclude-file C:\Users\johan\.restic\excludes.txt --tag hub >> C:\Users\johan\.restic\backup.log 2>&1
"%RESTIC%" forget --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --keep-yearly 3 --prune >> C:\Users\johan\.restic\backup.log 2>&1
```

Task Scheduler → Create Basic Task → Daily 02:00 → Start a program → 选这个 `.bat`。勾选 “Run whether user is logged on or not”，或让中枢自动登录。

外置盘必须在线并解锁。任务失败会写进日志；周五检查最近快照。

## private 仓库

`private` 用独立仓库和独立密码，不跟主仓库共用密码。

```powershell
restic init --repo E:\backup\restic\private
restic -r E:\backup\restic\private backup H:\hub\private --tag private
```

可以单独一个任务，也可以每周手动。密码单独存。

## MacBook 备份到中枢（可选）

需要中枢开 OpenSSH Server，MacBook 的公钥加到 `C:\Users\johan\.ssh\authorized_keys`。先确认 `ssh hub` 能登录。

在 `sftp hub` 里确认路径：

```
sftp> pwd
sftp> ls /E:/backup/restic
```

Windows 的 `E:` 在 OpenSSH 里通常写成 `/E:/...`，以 `sftp` 里看到的为准。

```bash
restic -r sftp:hub:/E:/backup/restic/macbook init
restic -r sftp:hub:/E:/backup/restic/macbook backup ~/dev ~/Zotero --exclude-file ~/.restic/excludes.txt --tag macbook
```

`~/files` 不重复备份，中枢已有。`~/inbox` 可选。用 SSH key，不要在命令行写密码；仓库密码用 `RESTIC_PASSWORD_FILE`。

## 异地副本

外置盘只有一份，不够。准备第二块盘，每季轮换一次，一块放在另一个地点。

也可以 `restic copy` 到第二个仓库：

```powershell
restic -r E:\backup\restic\hub copy --repo2 F:\backup\restic\hub
```

两个仓库的密码都要在。复制完跑一次 `check`。

## 安全

- 密码丢 = 数据丢。`pass` 加纸质副本。
- 仓库不要放进 Syncthing 或 iCloud，不要共享。
- 中枢开 BitLocker；外置盘也加密更好。
- `.pass` 文件只给当前用户读。
- 定期恢复演练，别等真丢数据才第一次用 restore。

## 常见问题

- **repository does not exist**：路径错，或还没 `init`。确认外置盘在线。
- **wrong password**：密码文件内容不对；注意换行和大小写。
- **permission denied**：换当前用户运行，或修目录 ACL。
- **prune 很慢**：正常。别中断，别同时跑两个 restic。
- **snapshot not found**：先 `snapshots` 看 ID。
- **SFTP 路径错**：进 `sftp hub` 用 `pwd`、`ls` 确认，不要猜盘符。
- **磁盘满**：先 `forget --prune`，再考虑换更大的盘或异地副本。

## 第一周

1. 中枢装 restic，初始化 `hub` 仓库。
2. dry-run，然后备份 `files`、`inbox` 和 `archive`。
3. `snapshots` 确认。
4. 恢复一个 README 到 `C:\restore`，验证。
5. 建每日任务，第二天看日志。
6. 再做 `private` 仓库。
7. MacBook 备份第三周再加。

## 检查清单

- [ ] 中枢装了 restic，`restic version` 正常
- [ ] `hub` 仓库已初始化，密码在 pass 和纸上
- [ ] `files`、`inbox`、`archive` 至少有一个快照
- [ ] 恢复演练通过
- [ ] 每日任务在跑，日志有记录
- [ ] `private` 独立仓库和独立密码
- [ ] 第二块盘或异地副本已安排
- [ ] 仓库不在 Syncthing/iCloud 里
