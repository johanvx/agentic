# 文件管理速查

**涉密 → `private`　研发 → `dev/<area>/`　短试 → `dev/labs/`　资产 → `files/`　待定 → `inbox/`**

## 五条硬红线

1. 新路径一律小写 ASCII + 连字符 + `YYYY-MM-DD`；中文与显示名放内容或 README。
2. `~/dev` 与 `~/Zotero` 绝不进 Syncthing。
3. `~/private` 与学生成绩绝不进 Git、`~/files` 或办公机。
4. 同步 ≠ 备份；核心区进多盘 restic 快照。
5. 一份正本，其余指针或只读导出；分叉必改名。

## 四区 + 冷存储热索引

```text
~/inbox        唯一捕获口，平铺，7 天内由 fs triage 批量清理（Syncthing）
~/dev/<area>/  正式项目：Git 仓库 + README(status/next)；fork 用 PROJECT.md（Git）
~/dev/labs/    轻量试验：免 Git、免 README；30 天 TTL（ws-* 为 14 天）
~/files        个人资产库：参考、事件/课程包、低频活文档、≤3 层（Syncthing + 版本）
~/files/_catalog/  自动生成的离线归档索引（archive.jsonl + CATALOG.md）
~/private      身份/财务/合同/学生隐私：中枢 + 加密随身盘 / 个人加密容器
<drive>/archive/   冷存储归档（保留原相对路径）与大数据集 <drive>/data/
```

## 常用命令（`uv run --no-project "$SKILL/scripts/fs.py"`）

| 场景 | 命令 |
| --- | --- |
| 周五巡检 / 命名检查 | `fs.py doctor` / `fs.py doctor --check-naming` |
| 离开设备前一键闸门 | `fs.py leave` |
| 新建项目 / 轻量试验 | `fs.py new project academic "Title"` / `fs.py new lab "Test"` |
| 规范化文件名 | `fs.py slug "[Lux, 2001] Monte Carlo.pdf"` |
| 扫描 inbox / 批量执行 | `fs.py triage` / `fs.py triage --apply plan.json --dry-run` |
| 一键归档 + 更新热索引 | `fs.py archive ~/dev/academic/p1 --target <drive>/archive --dry-run` |
| 离线检索归档 | `fs.py catalog search "keyword"` |
| 按今日提交起草日志 | `fs.py log draft` / `fs.py log query "#paper-1"` |

## 三个时钟

- **离机/收工（2 分钟）**：跑 `fs.py leave`；跑 `fs.py log draft` 记入集中日志 `YYYY/YYYY-MM-DD.md`；散落文件进 `~/inbox`。
- **每周五（5–10 分钟）**：跑 `fs.py doctor`；让 Agent 协助 `fs.py triage` 清零 inbox；归档 `done` 或 `next` 过期 >30 天项目；清到期 `labs/` 与 7 天以上 `scratch/`。
- **每季度（20 分钟）**：多块移动硬盘同步 restic 与归档；随机恢复演练；`fs.py catalog rebuild` 核对索引。

## AI Agent 协作边界

- **开发/写作**：在项目根或 `.worktrees/<branch>/` 中直接编辑 `src/`、`assets/` 与测试，通过 **Git 分支 + `git diff` 审查**把关；`output/` 只放编译/导出成品。
- **文件治理**：Agent 跑 `triage --json`、`doctor --json`、`log draft` 起草清单，人确认后再执行。
- **禁区**：未经明确批准不写 `~/files`、`~/private`、`archive/`、其他项目，不擅改 `next` 或直写集中日志。

## Zotero 与多盘

- **Zotero**：同步元数据/笔记/标注，关闭“同步全文内容”；PDF 由 ZotMoov 存为 linked file 放 `files/reference/papers/`；iPad 临时 promote/demote。
- **多盘/出差**：常驻盘 + 随身加密盘（带 restic 副本、冷 `archive/`、加密 `private/`），离线也能随时查与用。
