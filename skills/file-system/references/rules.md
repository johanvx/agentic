# 文件管理规则

> 目标：**少想文件，靠工具兜底。** 5 秒决定去处，一条命令完成巡检、归档与离机检查。
>
> 适用：多设备（macOS、Windows、Linux、iPadOS）+ 多块移动硬盘（含出差随身盘）+ AI Coding Agent 协作。
>
> 不在范围：`pass` 密码管理。

## 0. 一页总览

### 五条硬红线（其余规则皆为默认建议）

1. **路径红线**：新建路径一律小写 ASCII + 连字符 + `YYYY-MM-DD`；可读标题与中文留在内容、`README.md` 或 Zotero 元数据里。
2. **同步隔离红线**：Git 仓库（`~/dev`）和 Zotero 数据库（`~/Zotero`）**绝不进 Syncthing**。
3. **隐私隔离红线**：敏感文件只在 `private`（中枢、加密随身盘或端到端加密容器）；**绝不进 Git、`~/files` 或办公设备**。
4. **灾备红线**：同步 ≠ 备份；核心数据靠 restic 快照 + 多块移动硬盘留存。
5. **单一正本红线**：同一内容不留两份无说明的可编辑副本；确需分叉就改名并说明来源。

### 四区 + 冷存储（热索引）

按**同步、版本与安全边界**划区，方便记忆与执行：

```text
~/inbox/                    # 唯一捕获口；平铺；7 天内由 fs triage / Agent 批量清空
~/dev/                      # 活跃工作区（仅 Git，不进 Syncthing）
├── academic/               # 正式项目：每个项目一个 Git 仓库 + 极简 README
├── work/
├── personal/
├── contributions/          # 上游 fork：用 PROJECT.md 记 status/next，不改上游 README
├── learning/
└── labs/                   # 轻量试验区：免 Git、免 front matter；30 天 TTL（ws-* 为 14 天）
~/files/                    # 个人资产库（Syncthing + 历史版本；≤3 层目录）
├── academic/               # 论文终稿、会议包、课程包、报告、行政
├── personal/               # 职业、简历、旅行、住房、软件、照片（敏感件进 private）
├── work/                   # 不进仓库的工作文档（办公机可忽略 personal/）
├── reference/              # 论文 PDF（Zotero 链接）、书籍、标准、手册
├── templates/              # 只读模板
└── _catalog/               # 自动生成的冷存储热索引（archive.jsonl + CATALOG.md），离线可搜
~/private/                  # 敏感区（身份/财务/税务/合同/医疗/学生成绩）
                            # 仅存中枢、加密移动硬盘或个人设备加密容器；绝不进办公机

冷存储（中枢硬盘 + 移动硬盘 / 出差随身盘）：
<drive>/archive/            # 归档项目与旧集合（保留原相对路径）
<drive>/data/               # 大体量不可再生数据（不进 Git、不同步）
<drive>/backups/restic/     # restic 加密备份仓库
```

### 三个快速判断

1. **涉密或含学生隐私？** 是 → `private`。
2. **持续研发/需要 Git 版本历史？** 是 → `~/dev/<area>/<project>/`；若只是短期小脚本、临时实验或跨仓任务 → `~/dev/labs/`。
3. **参考资料、事件/课程打包、模板、或低频修订的非代码文档？** 是 → `~/files/`；拿不准先丢 `~/inbox/`，周五批量处理。

### 统一工具入口（`fs.py`）

规则执行尽量通过技能内置的 `scripts/fs.py`（零第三方依赖，用 `uv run --no-project` 运行，不要 `cd` 进技能目录）：

```bash
SKILL="<file-system 技能目录绝对路径>"
uv run --no-project "$SKILL/scripts/fs.py" doctor            # 健康仪表盘
uv run --no-project "$SKILL/scripts/fs.py" leave             # 离机前一键检查
uv run --no-project "$SKILL/scripts/fs.py" new project academic "Paper Title"
uv run --no-project "$SKILL/scripts/fs.py" new lab "Quick Benchmark"
uv run --no-project "$SKILL/scripts/fs.py" triage            # 扫描 inbox（只读）
uv run --no-project "$SKILL/scripts/fs.py" archive ~/dev/academic/paper-1 --target /Volumes/Drive/archive --dry-run
uv run --no-project "$SKILL/scripts/fs.py" catalog search "rod movement"
uv run --no-project "$SKILL/scripts/fs.py" log draft         # 按今日 git 提交起草日志
```

本机设备角色与路径（如中枢盘符、移动硬盘挂载点、集中日志目录）写入 `~/.config/file-system/config.json`（参考 `templates/config.example.json`），不写死在规则文档里。

---

## 1. 四区边界与目录策略

### `~/inbox`：零门槛捕获，批量清理

- 任何来不及分类的下载、截图、临时 PDF 先丢进 `~/inbox`。
- 保持平铺（不建子目录），任何条目不超过 **7 天**。
- 不必每天逐个手改文件名：周五让 Agent 结合 `fs.py triage --json` 一次性生成分类与改名计划，审阅后用 `fs.py triage --apply manifest.json` 批量执行。

### `~/dev`：正式项目与轻量 `labs/` 分层

1. **正式项目（`~/dev/<area>/<project>/`）**：
   - `area` 固定五个责任区：`academic`、`work`、`personal`、`contributions`、`learning`。不要按活动类型新建 `competitions/` 或 `teaching/` 顶层区。
   - 必须是 Git 仓库；根目录有 `README.md`（上游 fork 用 `PROJECT.md`），YAML front matter 写明 `status` 与 `next`。
   - 内部按需建目录，不预建空目录：
     - `src/`：代码、论文源码、课件源码等正本
     - `assets/`：小型输入（图、表、单个 <10 MB）
     - `output/`：编译/运行生成物（可随时重建，不进 Git）
     - `scratch/`：临时草稿（7 天 TTL，不进 Git）
     - `.worktrees/`：并行任务或 Agent 隔离工作树（不进 Git）
     - `AGENTS.md`：给 AI Agent 的项目构建/测试/边界说明
2. **轻量试验区（`~/dev/labs/`）**：
   - 存放三天小脚本、数据探查、一次性的调试复现（`YYYY-MM-<slug>/`，30 天无改动由 `doctor` 提醒清理）和跨仓 Agent 工作区（`ws-YYYY-MM-DD-<slug>/`，14 天 TTL）。
   - **免仪式**：不需要 Git、不需要 YAML front matter、不需要 `AGENTS.md`。如果某个实验长成了正式课题，再提升进 `~/dev/<area>/<project>/`。

### `~/files`：个人资产库与低频活文档

- `~/files` 存放参考资料、事件/课程包、模板，以及简历、个人文档、可复用表格等**低频修订的非代码文档**，由 Syncthing 的 Staggered Versioning 与 restic 提供历史版本保护。
- 活跃的代码仓库或高频协作项目放 `~/dev`，不进 `~/files`。
- **深度上限三层**（`files/<purpose>/<collection>/<item>/`），超过三层用文件名前缀平铺，不预建空文件夹；单个文件直接放，多个同类文件再建事件/课程文件夹。
- **典型归属**：
  - 参考文献 PDF：全部平铺在 `~/files/reference/papers/<surname>-<year>-<shorttitle>.pdf`，由 Zotero 链接管理（见 `references/zotero.md`）。
  - 会议材料：多个文件建 `~/files/academic/conferences/<year>-<acronym>/`，内部用 `paper-`、`slides-`、`poster-`、`certificate-`、`receipt-` 前缀平铺；仅有单篇论文 PDF 可直接放 `~/files/academic/publications/`。
  - 教学材料：备课源码在 `~/dev/academic/course-<id>/`；定稿课件与作业归档在 `~/files/academic/courses/<year>-<season>-<id>-<shortname>/`；**学生名单与成绩单只进 `private/teaching/`**。
  - 竞赛材料：开发期在 `~/dev/<area>/<name>/`；最终提交件与证书放 `~/files/<area>/competitions/<year>-<name>/`。
- **`~/files/_catalog/`**：由 `fs.py archive` 与 `fs.py catalog rebuild` 自动维护，存放 `archive.jsonl` 和 `CATALOG.md`，不要手工编辑。

### `~/private`：敏感数据隔离

- 放：身份、护照、签证、银行、税务、合同、保险、医疗、法务、学生成绩与个人隐私数据。
- 物理落点：中枢加密卷 + 随身加密移动硬盘；若需在个人主力笔记本（如 MacBook）离线访问，使用端到端加密容器（Cryptomator / gocryptfs，详见 `references/storage-and-vault.md`）。
- 办公设备严禁同步 `~/private` 与 `~/files/personal/`（`fs.py doctor --role office` 会自动报警）。

---

## 2. 集中式日志（Centralized Log）

使用单一时间流日志，集中记录所有项目的日常进展：

- **存放位置**：集中放在个人控制室或专门日志仓库（例如 `~/dev/personal/log/` 或 `~/dev/academic/phd/log/`），按 `YYYY/YYYY-MM-DD.md` 组织，路径配入 `~/.config/file-system/config.json` 的 `log_dir`。
- **项目关联**：每天只写一个文件，用 `#<project-slug>` 标题或标签关联对应项目（示例模板见 `templates/daily-log.md`）。
- **零摩擦起草**：收工前跑 `uv run --no-project "$SKILL/scripts/fs.py" log draft`，自动汇总当天所有活跃 Git 仓库的提交记录生成草稿，人只需补上“卡在哪 / 下一步”。
- **跨归档检索**：项目归档搬走后，历史工作记录依然完整留在时间流里，用 `fs.py log query "#paper-1"` 或 `rg` 秒查。

---

## 3. 项目生命周期、归档与冷热索引

### 状态流转

| 状态 | 位置 | 触发条件 | 动作 |
| --- | --- | --- | --- |
| 捕获 | `~/inbox` | 新文件到达 | 7 天内由 `fs triage` 批量分流或删除 |
| 试验 | `~/dev/labs` | 短期探索 / 多仓任务 | 30 天（`ws-*` 14 天）到期删除或提升为正式项目 |
| 活跃 | `~/dev/<area>/<project>` | `status: active` 且有未来 `next` | 正常开发与同步 |
| 暂停 | `~/dev/<area>/<project>` | `status: paused` 且有复查日期 | 超过 `next` 30 天触发归档 |
| 归档 | `<drive>/archive/dev/<area>/<project>` | `status: done`、`next` 为空、或 `next` 过期 >30 天 | 跑一条 `fs.py archive` 整体搬走并更新热索引 |

### 一键归档与复活

使用 `fs.py archive` 一键完成归档；先 `--dry-run` 预览，确认后执行：

```bash
uv run --no-project "$SKILL/scripts/fs.py" archive ~/dev/academic/paper-1 \
  --target /Volumes/TravelDrive/archive \
  --reason done \
  --outcome "Published in ANE 2027" \
  --clean-ephemeral \
  --dry-run
```

`fs.py archive` 会自动完成：校验 git 干净已推送 → 清理 `scratch/` 与 `output/`（若指定）→ 更新 `status` → 生成 `ARCHIVED.md` → 打 `archive/YYYY-MM-DD` tag → 完整复制到目标归档根并校验文件数 → 删除本地副本 → **自动更新 `~/files/_catalog/archive.jsonl` 和 `CATALOG.md`**。

- **离线检索**：在任何设备上跑 `fs.py catalog search <关键词>`，即可查到归档日期、结论、Git 远程地址与冷存储位置。
- **复活**：把归档目录拷回 `~/dev/<area>/<project>`，`status` 改 `active`，补新 `next`，打 `git tag reactivated/YYYY-MM-DD`，`ARCHIVED.md` 改名为 `HISTORY.md`。

---

## 4. AI Agent 协作协议

以 **Git 隔离** 保障项目安全，以 **人工审批清单** 保障文件整理安全：

### 作为开发 / 写作协作者

- **工作目录**：在目标项目根或其 `.worktrees/<task>/` 中启动 Agent；跨仓库任务用 `fs.py new lab "<task>" --ws` 在 `~/dev/labs/ws-YYYY-MM-DD-<task>/` 中工作。
- **安全边界靠 Git，不靠拷贝**：
  - 当用户明确分配了项目内的开发或写作任务时，Agent **直接编辑 `src/`、`assets/` 与测试**，正常编译和跑测试；
  - 大型或高风险改动优先在独立 Git 分支或 `.worktrees/<branch>/` 中进行；
  - 人类通过 `git diff` 审查后再决定提交。
- **`output/` 用途**：只放编译/渲染/导出的成品（PDF、投稿包、构建产物），可随时重建。
- **硬禁区**：未经用户明确批准，Agent 禁止写 `~/files`、`~/private`、`archive/`、其他项目仓库，禁止直接修改项目 `README.md` 里的 `next` 决策字段，禁止向集中日志静默写入内容（可生成草稿供人确认）。

### 作为文件治理整理员（Human-in-the-loop）

把最机械的维护交给 Agent 起草、人类一键批准：
1. **Inbox 批量分流**：Agent 跑 `fs.py triage --json`，结合文件内容/标题给出目标路径与规范文件名，生成 JSON 清单，用户确认后用 `fs.py triage --apply` 执行。
2. **收工日志起草**：Agent 跑 `fs.py log draft`，把当天 commit 和会话结论浓缩成 3–5 行供用户贴入集中日志。
3. **周五巡检**：Agent 跑 `fs.py doctor --json`，只列出最需要处理的前几项（超期 inbox、超过 30 天未动的项目、到期 labs、未推送仓库），不制造噪音。

---

## 5. 维护节律（三个时钟）

只需记住三个低摩擦节律：

| 时钟 | 耗时 | 动作 |
| --- | --- | --- |
| **离机 / 收工** | 2 分钟 | 跑 `fs.py leave` 确认无脏仓/未推送/冲突；跑 `fs.py log draft` 记三行日志；散落文件丢 `~/inbox` |
| **每周五** | 5–10 分钟 | 跑 `fs.py doctor`；让 Agent 协助 `fs.py triage` 清空 inbox；归档已完成或过期 >30 天项目；确认最近备份与磁盘余量 |
| **每季度** | 20 分钟 | 用另一块移动硬盘同步最新 restic 与归档；随机恢复一个文件和一个仓库到 `/tmp` 做恢复演练；用 `fs.py catalog rebuild` 核对离线索引 |

---

## 6. 多设备、多移动硬盘与备份

| 内容 | 同步 / 传递方式 | 备份方式 |
| --- | --- | --- |
| `~/dev` 正式项目 | Git（GitHub / 自建远程） | Git 远程 + restic 备份 |
| `~/dev/labs` | 不同步 | 仅按需备份，默认可丢弃 |
| `~/files`、`~/inbox` | Syncthing（中枢 + 个人设备；办公机忽略 `personal/`） | restic（多块移动硬盘） |
| `~/private` | 中枢 + 随身加密移动硬盘（可选 Cryptomator 容器同步到个人笔记本）；**绝不上办公机** | 独立 restic 仓库与独立密码 |
| `archive/`、`data/` | 中枢硬盘 + 出差随身盘（按需挂载或可选只读 SMB）；离线靠 `~/files/_catalog/` 检索 | restic + 多盘冗余 |
| Zotero | Zotero 官方数据同步（关“同步全文内容”）；PDF 放 `files/reference/papers/` | `~/Zotero` 纳入 restic |

- **多移动硬盘 + 随身盘策略**：日常至少维护两块外置盘，兼顾常驻备份与出差离线可用：
  - **常驻盘**：留在中枢或住处，承担日常 `restic` 备份与冷存储。
  - **随身/异地盘**：出差随身携带，离线直接访问 `archive/`、`data/` 与加密 `private/`；返程后用 `restic copy` 或 `rsync` 同步差异。
  - **可选云端扩展**：未来需要全自动异地灾备时，`restic` 可零改动新增 S3/B2/R2 加密云端仓库（详见 `references/restic.md`）。

---

## 7. 规则维护

- 觉得哪条规则不顺手随时调整，让系统始终服务于你的实际习惯。
- 修改后同步更新 `references/rules.md`、`references/cheatsheet.md` 与 `assets/cheatsheet.typ`（重编 `cheatsheet.pdf`）；若涉及脚本行为同步更新 `scripts/fs.py` 与 `scripts/test_fs.py`。

### 分册索引

| 文件 | 用途 |
| --- | --- |
| `references/cheatsheet.md` | 一页速查 |
| `references/naming.md` | 命名规范、字符替换表、与 `fs.py slug` 对齐 |
| `references/zotero.md` | 文献元数据、笔记、ZotMoov 链接 PDF、iPad promote/demote |
| `references/syncthing.md` | `files` 与 `inbox` 同步、忽略规则、冲突处理 |
| `references/restic.md` | 多移动硬盘备份、保留策略、恢复演练与可选云端扩展 |
| `references/storage-and-vault.md` | 外置/随身盘、加密容器（Cryptomator/gocryptfs）与可选 SMB 挂载 |
