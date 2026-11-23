# 文件管理速查

**会改 → `dev`　不改 → `files`　没下一步 → `archive`　没想好 → `inbox`**

## 四区加保险柜

```
~/inbox      最多 7 天，平铺
~/dev        一个项目一个 Git 仓库，README 有 next
~/files      记录与参考，最多三层，不放草稿
~/archive    没有下一步的项目，整体搬走（仅中枢）
~/private    身份/财务/法务（仅中枢，不同步）
```

同步：`dev` = Git；`files`/`inbox` = Syncthing；`archive`/`private` = SMB。

## 三个判断

1. 还会再编辑吗？会 → `dev`；不会 → `files`。
2. 有项目吗？有 → 项目根；没有 → `files` 按用途。
3. 项目还有下一步吗？有 → 留 `dev`；没有 → `archive`。

## 六条不变量

1. 一个文件只有一个正本，其余是指针或只读导出。
2. `dev` 每个项目是 Git 仓库，有 `README.md`，写 `status` 和 `next`。
3. `files` 不放还在编辑的项目文件。
4. `inbox` 是平的，最多 7 天。
5. 归档以项目为单位，绝不按文件拆。
6. 离开设备前：提交、推送、同步完成。

## 五个时钟

| 时钟 | 用时 | 动作 |
| --- | --- | --- |
| 每天关机 | 5 分钟 | 日志三行；散落文件进 inbox |
| 每周五 | 10 分钟 | inbox 清零；项目过一遍；清 scratch；备份检查 |
| 每月首个周五 | 15 分钟 | 去重、删除、归档旧集合、查 private |
| 每季度 | 30 分钟 | 归档复盘、保留策略、设备审计、恢复演练 |
| 事件 | 当场 | 新项目、结项、换设备、磁盘满、冲突 |

## 周五 10 分钟

- [ ] `~/inbox`、下载、桌面、iPad 暂存：归档、提升、删除
- [ ] `fs-audit.py` 显示没有缺 README 或 `next`
- [ ] 没有 `next` 或 `next` 过期 30 天的项目归档
- [ ] 脏仓库提交推送；`scratch/` 七天以上的删掉
- [ ] 最近备份小于 48 小时；磁盘剩余大于 15%
- [ ] 记一个失败点，最多改一条（`friday-review.md` 第 7 节）

## 项目内部

`README.md`（status / next）· `journal/`（YYYY-MM-DD）· `src/`（正本）· `assets/`（小输入）· `output/`（可删）· `scratch/`（7 天）

## 归档与复活

**归档**：推送并打 tag → README 改 done/paused → 加 `ARCHIVED.md` → 移到 `hub:/archive/...` → 记 `INDEX.md`。

**复活**：移回 `~/dev` → README 改 active 并写 `next` → 打 `reactivated` tag。

## Zotero

元数据、笔记、标注同步；PDF 用 linked file 放 `files/reference/papers`。关闭“同步全文内容”。iOS 只认 stored，临时 promote。

## Agent

- 当前目录 = 项目根；一个项目同时一个 Agent。
- 自由写 `scratch/`、`output/`；`src/`、`assets/`、README 要人确认；`journal/` 只能人写。
- 禁止写 `files`、`archive`、`private`、其他项目。
- 多仓库任务放 `dev/experiments/ws-YYYY-MM-DD-*`，14 天删。
