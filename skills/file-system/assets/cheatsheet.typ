#set page(
  paper: "a4",
  margin: (x: 15mm, y: 13mm),
)
#set text(
  font: ("Noto Sans CJK SC", "PingFang SC", "Heiti SC"),
  size: 8.6pt,
  lang: "zh",
  region: "cn",
)
#set par(leading: 0.58em, spacing: 0.55em)
#show raw: set text(font: ("Menlo", "Noto Sans CJK SC"), size: 7.9pt)
#show heading.where(level: 1): it => {
  set text(size: 13.5pt, weight: "bold")
  block(below: 0.45em, it.body)
}
#show heading.where(level: 2): it => {
  set text(size: 9.6pt, weight: "bold", fill: rgb("#1f3a5f"))
  block(above: 0.85em, below: 0.35em, {
    it.body
    v(-0.25em)
    line(length: 100%, stroke: 0.4pt + luma(200))
  })
}

= 文件管理速查

#block(
  fill: luma(245),
  inset: (x: 8pt, y: 5.5pt),
  radius: 3pt,
  width: 100%,
)[
  *涉密 → `private`* #h(1.2em)
  *研发 → `dev/<area>/`* #h(1.2em)
  *短试 → `dev/labs/`* #h(1.2em)
  *资产 → `files/`* #h(1.2em)
  *待定 → `inbox/`*
]

== 五条硬红线
#enum(tight: true, spacing: 0.35em,
  [新路径一律小写 ASCII + 连字符 + `YYYY-MM-DD`；中文与可读显示名放内容、README 或 Zotero 元数据。],
  [`~/dev`（`.git`）与 `~/Zotero`（SQLite）*绝不进 Syncthing*。],
  [`~/private` 与学生成绩*绝不进 Git、`~/files` 或办公设备*。],
  [同步 ≠ 备份；核心区进多移动硬盘 `restic` 加密快照（`private` 独立仓库独立密码）。],
  [一份正本，其余为指针或只读导出；确需分叉必改名并注明来源。],
)

== 四区 + 冷存储热索引
#table(
  columns: (auto, 1fr, auto),
  inset: (x: 5pt, y: 3.5pt),
  stroke: (x: none, y: 0.3pt + luma(215)),
  align: left,
  table.header([*位置*], [*内容与边界*], [*同步 / 存储*]),
  [`~/inbox`], [唯一捕获口，平铺，7 天内由 `fs triage` / Agent 批量清空], [Syncthing],
  [`~/dev/<area>/`], [正式项目：Git 仓库 + `README.md`（`status`/`next`）；上游 fork 用 `PROJECT.md`], [Git],
  [`~/dev/labs/`], [轻量试验区：免 Git、免 README；30 天 TTL（`ws-YYYY-MM-DD-*` 为 14 天）], [本地],
  [`~/files/`], [个人资产库：参考、事件/课程包、模板、低频活文档；目录 ≤ 3 层], [Syncthing + 版本],
  [`~/files/_catalog/`], [自动生成的冷存储离线索引（`archive.jsonl` + `CATALOG.md`），勿手改], [随 `files` 同步],
  [`~/private/`], [身份/财务/合同/医疗/学生隐私；绝不进办公机], [加密随身盘 / 容器],
  [`<drive>/archive/`], [冷存储归档（保留原相对路径）与大数据集 `<drive>/data/`], [中枢 + 随身盘],
)

== 常用命令（`uv run --no-project "$SKILL/scripts/fs.py" ...`）
#table(
  columns: (auto, 1fr),
  inset: (x: 5pt, y: 3.5pt),
  stroke: (x: none, y: 0.3pt + luma(215)),
  align: left,
  table.header([*场景*], [*命令*]),
  [健康巡检 / 命名检查], [`fs.py doctor`　｜　`fs.py doctor --check-naming`　｜　`--role office`],
  [离开设备前闸门], [`fs.py leave`（检查脏仓、未推送、无 upstream、同步冲突）],
  [新建项目 / 轻量试验], [`fs.py new project academic "Title"`　｜　`fs.py new lab "Test" [--ws]`],
  [规范化路径名], [`fs.py slug "[Lux, 2001] O'Brien & Müller C++ #3.pdf"`],
  [批量清理 inbox], [`fs.py triage --json` → 审批清单 → `fs.py triage --apply plan.json [--dry-run]`],
  [一键归档 + 更新索引], [`fs.py archive ~/dev/academic/p1 --target <drive>/archive --clean-ephemeral --dry-run`],
  [离线检索 / 重建索引], [`fs.py catalog search "keyword"`　｜　`fs.py catalog rebuild --archive-root <path>`],
  [集中日志起草与检索], [`fs.py log draft`（汇总当日 git 提交）　｜　`fs.py log query "#paper-1"`],
)

== 三个时钟
#table(
  columns: (auto, auto, 1fr),
  inset: (x: 5pt, y: 3.5pt),
  stroke: (x: none, y: 0.3pt + luma(215)),
  align: left,
  table.header([*时钟*], [*耗时*], [*核心动作*]),
  [离机 / 收工], [2 分钟], [跑 `fs.py leave`；跑 `fs.py log draft` 记入集中日志 `YYYY/YYYY-MM-DD.md`；散落文件丢 `~/inbox`],
  [每周五], [5–10 分钟], [跑 `fs.py doctor`；Agent 协助 `fs.py triage` 清 inbox；归档 `done` 或 `next` 过期 >30 天项目；清到期 `labs/` 与 7 天以上 `scratch/`],
  [每季度], [20 分钟], [多移动硬盘同步 `restic copy` 与归档；随机恢复演练到 `/tmp`；`fs.py catalog rebuild` 核对索引],
)

== AI Agent 协作边界（Git-First）
#list(tight: true, spacing: 0.35em,
  [*开发与写作*：在项目根或 `.worktrees/<task>/` 直接编辑 `src/`、`assets/` 与测试，通过 *Git 分支 + `git diff` 审查*把关；`output/` 只放编译/导出成品。],
  [*文件治理整理员*：由 Agent 跑 `triage --json`、`doctor --json`、`log draft`、`archive --dry-run` 生成计划，人类一键审批后再执行。],
  [*硬禁区*：未经明确批准不写 `~/files`、`~/private`、`archive/` 或其他项目；不擅改 `next:`，不静默直写集中日志。],
)

== Zotero 与多移动硬盘
#list(tight: true, spacing: 0.35em,
  [*Zotero*：开启数据同步，关闭“同步全文内容”；PDF 由 ZotMoov 存为 linked file 平铺在 `~/files/reference/papers/`；iPad 阅读时临时 promote，读完 demote。],
  [*多盘与出差*：常驻外置盘 + 随身加密移动硬盘（携带 `restic` 副本、冷 `archive/`、加密 `private/`），离线也能随时查、用、归档；回家后增量同步。],
)
