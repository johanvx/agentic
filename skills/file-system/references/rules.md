# 文件管理规则

> 目标：任何文件 30 秒内决定去处；任何一周 10 分钟把系统收回正轨。
>
> 适用：六台设备（macOS、Windows、Linux、iPadOS），iPad 只做采集与阅读，住处 Windows 主机是中枢与备份点。
>
> 不在范围：`pass` 密码管理。
>
> `hub:` 指住处 Windows 主机的共享根。macOS 挂载为 `/Volumes/hub`，Linux 为 `/mnt/hub`，Windows 为 `H:\hub`。

## 怎么用这份文档

- **规则的所有者是你。** Agent 不改规则，别人也不改。
- **这份文档是完整的。** 新机器从第 0 节开始；迁移现有机器时，看原目录的 `migration.md`，它不在本技能内。
- **前四周冻结。** 只使用，不修改。每周五在 `journal/YYYY-MM-DD/friday-review.md` 的第 7 节记录一个失败点。四周后才允许改，一次只改一条。
- **失败点写在哪里。** 把 `templates/friday-files.md` 粘到当天 `friday-review.md` 的末尾。它和当天的 journal 在一起，不另建日志。
- **规则正文改在哪里。** 决定改的时候，编辑本目录的 `references/rules.md`，同时改 `references/cheatsheet.md`；Pi 里运行 `/reload` 或新开会话生效，Antigravity CLI 直接读取原目录。两套工具都直接加载这份目录，没有运行副本要同步。没被采纳的候选改动留在 journal，不进规则。
- **四周后。** 一条规则从未用上，就删掉它。

这套规则的目的，是让你少想文件，不是多一个系统。

本文件是技能的规则参考。`references/` 放规则分册，`templates/` 放模板，`scripts/` 放脚本。Agent 的工作目录是用户项目，不是技能目录，所以命令一律用技能目录的绝对路径，不要 `cd` 进技能目录。

### 每周五为什么跑 fs-audit.py

`fs-audit.py` 是只读仪表盘。它扫描 `~/inbox`、`~/dev`、`~/files`，列出：inbox 最老的条目、缺 README 或 `next` 的项目、脏仓库、未推送或落后的提交、7 天以上的 `scratch/`、同步冲突、磁盘余量。它不修改任何文件，不需要安装，只要有 Python 3。

跑法：

```bash
# 技能目录的绝对路径；Agent 会在技能清单里给出，不要假设位置
SKILL="$HOME/dev/personal/agentic/skills/file-system"
python3 "$SKILL/scripts/fs-audit.py" --root "$HOME"
```

现在跑会报很多“no next”，因为项目还没有 front matter。迁移后逐项消掉。不想跑也可以，周五清单仍然有效；它只是替你做记忆。

### templates/ 里有什么

下面说的是技能根目录的 `templates/`；`files/templates/` 是你放已填写模板副本的集合，不是这里。

| 文件 | 什么时候用 |
| --- | --- |
| `project-README.md` | 新项目。复制成 `README.md`，填 `status`、`next`、`repo`。 |
| `AGENTS.md` | 新项目。复制成 `AGENTS.md`，写构建、测试、禁止事项。 |
| `ARCHIVED.md` | 归档项目。和项目一起移动。 |
| `gitignore.txt` | 新仓库。复制成 `.gitignore`。 |
| `friday-files.md` | 每周五。粘到当天 `friday-review.md` 第 7 节。 |

模板只读。复制后填写，不改模板本身。

### 怎么同步

| 内容 | 方式 |
| --- | --- |
| `dev` | Git（GitHub 或本地服务器） |
| `files`、`inbox` | Syncthing |
| `archive`、`private` | SMB，只在中枢（见 `smb.md`） |
| Zotero | Zotero 数据同步 |
| `data` | 只在中枢 |

Syncthing 的安装和第一次设置见 `syncthing.md`。restic 的安装和备份见 `restic.md`。SMB 的共享和挂载见 `smb.md`。第一周先不做；本地结构搬好后，再从中枢开始。

### 分册

| 文件 | 用途 |
| --- | --- |
| `naming.md` | 文件和文件夹的命名、大小写、非法字符替换 |
| `syncthing.md` | `files`、`inbox` 的同步 |
| `restic.md` | 备份、保留、恢复 |
| `smb.md` | `archive`、`private`、`data` 的只读访问 |
| `zotero.md` | 文献元数据、笔记、PDF 链接 |
| `cheatsheet.md` | 一页速查 |

## 0. 一页速查

### 四区，外加一个保险柜

```
新东西 → inbox → dev（还在编辑）→ archive（没有下一步）
                    └→ files（不再编辑）
private：只在中枢，独立于四区
```

| 区 | 放什么 | 停留时间 | 一句话 |
| --- | --- | --- | --- |
| `~/inbox` | 还没分类的东西 | 最多 7 天 | 先接住，再决定 |
| `~/dev` | 还在编辑的项目 | 周到月 | 一个项目一个仓库 |
| `~/files` | 记录、参考、最终版 | 年到永久 | 不再编辑的东西 |
| `hub:/archive` | 没有下一步的项目 | 月到永久 | 整体搬走，不拆散 |
| `hub:/private` | 身份、财务、法务 | 永久 | 只在中枢，不同步 |

`archive` 和 `private` 只在住处 Windows 主机上。笔记本通过 SMB 按需访问，不在本地长期保留。

### 三个判断

1. 还会再编辑吗？会 → `dev`；不会 → `files`。
2. 属于哪个项目？有 → 项目根；没有 → `files` 按用途。
3. 项目还有下一步吗？有 → 留在 `dev`；没有 → `archive`。

### 六条不变量

1. 一个文件只有一个正本。其他位置只能是指针或只读导出。
2. `~/dev/<area>/<project>` 是一个 Git 仓库，根目录有 `README.md`，写明 `status` 和 `next`。
3. `~/files` 不放还在编辑的项目文件。
4. `~/inbox` 是平的，任何东西最多 7 天。
5. 归档以项目为单位整体移动，绝不按文件拆。
6. 离开一台设备前，工作区必须干净：提交、推送、同步完成。

### 五个时钟

| 时钟 | 用时 | 动作 |
| --- | --- | --- |
| 每次关机 | 5 分钟 | 写日志三行；散落文件进 inbox |
| 每周五 | 10 分钟 | inbox 清零；项目过一遍；清理 scratch；备份检查 |
| 每月第一个周五 | 15 分钟 | 去重、删除、归档旧集合、private 检查 |
| 每季度 | 30 分钟 | 归档复盘、保留策略、设备审计、恢复演练 |
| 事件触发 | 当场 | 新项目、结项、换设备、磁盘满、冲突 |

## 1. 常见场景，直接答案

| 问题 | 答案 |
| --- | --- |
| 进行中的项目放哪 | `~/dev/<area>/<project>/`，一个项目一个 Git 仓库 |
| 每日记录放哪 | 项目内 `journal/YYYY-MM-DD/`；跨项目的计划与复盘放控制室 |
| 工作文件、草稿放哪 | 项目内 `scratch/`，7 天；定稿进 `src/` 或 `assets/` |
| Agent workspace 放哪 | 项目根；多仓库任务用 `~/dev/experiments/ws-YYYY-MM-DD-*` |
| 什么时候清 inbox | 每周五；任何条目不超过 7 天 |
| 什么时候整理工作文件 | 每周五 10 分钟；journal 只索引，`scratch/` 清空 |
| 什么时候进 archive | 没有 `next`、`next` 过期 30 天、或已完成；周五 |
| 什么时候出 archive | 出现新 `next`；移回 `dev`，打复活 tag |
| 一个文件多处用 | 一处正本，其余指针；复制仅限只读导出 |
| 多份时以哪份为准 | 维护它生命周期的项目那份；两份可编辑就是分叉 |
| 会议材料放哪 | `files/academic/conferences/<year>-<event>/`；活跃项目在 `dev` |
| 竞赛项目放哪 | `dev/academic/<name>/` 或 `dev/personal/<name>/`；最终记录进 `files/.../competitions/<year>-<name>/` |
| 教学项目放哪 | 备课在 `dev/academic/course-<id>/`；课程材料进 `files/academic/courses/...`；学生数据进 `hub:/private/teaching/...` |
| 一个文件要不要建文件夹 | 一个文件不建；同一事件、课程、项目有多个文件才建 |
| 集合用单数还是复数 | 集合用复数，事件用单数 |

## 2. 这套规则解决什么问题

五个常见问题：

- **按“东西是什么”分类，没按“事情做到哪”分类。** `files` 和 `dev` 是类型，不是进度；进行中的项目没有家。
- **项目没有生命周期。** 目录树一次画到 `submission/output`，没有出生、暂停、完成、归档的位置。
- **归档分散。** 代码归档在一个树，文档归档在另一个树，一个跨代码和文档的项目会被拆开。
- **目录树太深，记不住。** 路径的成本高于它节省的时间。
- **规则没有时间。** “整理 inbox”没有说多久一次，所以永远可以以后再说。

这套规则只用两个分类原则：按用途分 `files`，按责任分 `dev`。其余按状态流动。

## 3. 模型与目录

### 项目还是集合

先分清两样东西。

**项目**：有明确产出，跨多次工作会话，有正本需要持续维护，有下一步动作。放 `dev`，用 Git。

**集合**：一组记录或参考，没有下一步动作，不需要版本历史。放 `files`，不用 Git。

判断只需要问：这件事会跨多次会话做吗？有需要持续维护的正本吗？如果都是“不”，它是集合。一次旅行、一次报销、一门已经上完的课，都是集合。一篇论文、一个代码库、一个博士课题，都是项目。

集合可以变成项目：把要编辑的部分移到 `dev`，记录留在 `files`。项目也可以变成集合：最终 PDF 进 `files`，源文件归档。

控制室是管计划、复盘、模板的项目，例如 `~/dev/academic/phd`。它不存放论文正文；论文正文在自己的项目里。

### 目录

```
~/
├── inbox/                     # 捕获；平铺；7 天清零
├── dev/                       # 进行中；每个项目一个 Git 仓库
│   ├── academic/              # 博士、论文、课程、实验
│   ├── work/                  # 雇主或客户
│   ├── personal/              # 个人项目、dotfiles、工具
│   ├── contributions/         # 修改过的上游项目
│   ├── learning/              # 教程、练习、学习仓库
│   └── experiments/           # 短期试验；30 天 TTL
├── files/                     # 记录与参考；不再编辑
│   ├── academic/              # 出版物、会议、竞赛、课程材料、行政、报告
│   ├── personal/              # 职业、旅行、住房、软件（敏感记录在 private）
│   ├── work/                  # 工作记录（不进仓库的部分）
│   ├── reference/             # 论文 PDF、书、标准、手册、课程阅读
│   └── templates/             # 只读模板
├── archive/                   # 仅中枢；dev/ 与 files/ 的冷存储
└── private/                   # 仅中枢；加密；不同步
```

中枢另有：

```
hub:/data/                     # 大文件数据，不进 Git，不同步
hub:/backups/                  # restic 仓库
```

文献条目、笔记、标注在 Zotero。PDF 作为 linked file 放 `files/reference/papers/<author>-<year>-<shorttitle>.pdf`，由 Syncthing 同步。`files/reference` 也放书、标准、手册、课程阅读。身份、财务、健康、法务、合同在 `hub:/private`，不在 `files`。详见 `zotero.md`。

规则：

- `dev/<area>/<project>` 必须是 Git 仓库。不是仓库的东西不属于 `dev`。
- 例外：`dev/experiments/ws-YYYY-MM-DD-*` 是临时工作区，不是项目；14 天删除。
- `files` 从 `files/` 往下最多三层目录。需要第四层，说明它其实是项目，放 `dev`。
- `archive` 保持原相对路径：`dev/academic/paper-1` → `archive/dev/academic/paper-1`。恢复时不用想。
- 目录名用 ASCII 小写连字符。文件名尽量 ASCII；中文标题写在内容里。已有目录不强制改名，新目录遵守。完整规则、字符替换表和例子见 `naming.md`。
- 日期一律 `YYYY-MM-DD`。不用 `final`、`new`、`old`、`v2` 这类状态名。

为什么目录名要 ASCII：macOS 用 NFD，Linux 用 NFC，Windows 又是另一套。中文和重音字符在同步、Git、压缩包里会出现“看起来一样、实际两个”的文件。内容可以用任何语言，路径不要。

macOS 上 `~/Projects` 和 `~/projects` 是同一个目录，Linux 上是两个。不要依赖大小写。

### 文件夹还是文件

先决定要不要建文件夹。

- 一个文件：不建文件夹，直接放。一个会议只有一张 PPT，放 `files/academic/talks/2026-11-17-group-meeting-slides.pdf`。
- 同一事件、课程、项目有多个文件：建一个文件夹。会议论文加 PPT、海报、证书，建事件文件夹。
- `files` 集合里只有一个文件夹：拍平。`dev` 项目的标准目录是例外。
- 需要第四层：它其实是项目，放 `dev`；或者把类型写进文件名。
- 不预建空文件夹。第二个文件来了再建。空文件夹是承诺，不是占位。

### 单复数

- 集合用复数：`conferences`、`competitions`、`courses`、`publications`、`talks`、`templates`、`papers`、`books`、`standards`、`manuals`。
- 单个事件用单数：`2026-corphy`、`2027-robocup`、`2026-autumn-is7003-english`。
- 不可数概念用单数：`reference`、`work`、`archive`、`private`、`travel`、`finance`、`administration`、`teaching`。

所以是 `files/academic/conferences/2026-corphy/`，不是 `files/conference/2026-corphy/`，也不是 `conferences/2026-corphy-conference/`。

### 嵌套：`files` 最多三层

```
files/<purpose>/<collection>/<item>/
```

- 第一层是用途：`academic`、`personal`、`work`、`reference`、`templates`。
- 第二层是集合类型：`conferences`、`courses`、`publications`、`talks`。
- 第三层是具体事件或年份：`2026-corphy`。

会议论文和 PPT 的集合：

```
files/academic/conferences/2026-corphy/
├── README.md
├── paper-2026-corphy-rod-movement.pdf
├── slides-2026-corphy-rod-movement.pdf
├── poster-2026-corphy-rod-movement.pdf
├── certificate-attendance.pdf
├── receipt-2026-10-15-registration.pdf
└── program.pdf
```

- 为什么不是 `files/conference/...`：`files` 第一层是用途，不是文档类型。会议属于学术用途，`academic` 在前。
- 为什么不是 `conference` 单数：第二层装很多会议，用复数。
- 为什么不是 `2026-corphy-conference`：父目录已经说 `conferences`，不重复。
- 城市默认写在事件 README 的 `city:`，不进文件夹名。只有同名同年冲突，或城市是官方名称的一部分，才把城市放进文件夹。默认顺序是 `2026-corphy-shanghai`；如果官方名称以城市开头，按官方名称写，例如 `2026-shanghai-transport-conference`。不要用 `2026-shanghai-corphy` 作为默认。
- 为什么不再建 `slides/`、`receipts/`：那会到第四层。用文件名前缀区分。
- 会议论文的正本放事件文件夹。如果同一工作后来有期刊版，期刊版放 `files/academic/publications/`，事件 README 链接；同一版 PDF 不要放两处。
- 只有一个会议论文 PDF、没有其他材料：放 `files/academic/publications/`，不建事件文件夹。
- `talks/` 放不属于某个会议的单次报告；会议内的报告放事件文件夹。
- 非学术会议放对应的用途：`files/work/conferences/` 或 `files/personal/conferences/`。
- 会中照片多时放 `files/personal/photos/2026-corphy/`，事件 README 链接；不要在事件文件夹里再建第四层。

事件文件夹的 `README.md` 只写：日期、地点、角色、论文和幻灯片链接、报销状态。它不需要 `status` 和 `next`；那是 `dev` 项目的事。

课程同理：

```
files/academic/courses/2026-autumn-is7003-english/
├── README.md
├── handout-01-course-overview.pdf
├── slide-01-introduction.pdf
├── assignment-01-summary.pdf
└── exam-01-midterm.pdf
```

不建 `handouts/`、`slides/`、`assignments/`，用前缀。

项目不受 `files` 的三层限制。项目是另一棵树：

```
dev/academic/paper-1-rod-movement/
├── README.md
├── journal/
├── src/
├── assets/
├── output/
└── scratch/
```

活跃的会议论文在 `dev` 做，会议结束后归档；最终论文、PPT、海报、证书进 `files/academic/conferences/2026-corphy/`。

### 建不建文件夹，一张表

| 情况 | 做法 | 例 |
| --- | --- | --- |
| 一个文件 | 不建文件夹 | `files/personal/finance/receipts/2026-10-15-bookstore.pdf` |
| 同一事件多个文件 | 建事件文件夹 | `files/academic/conferences/2026-corphy/` |
| 同一课程多个文件 | 建课程文件夹 | `files/academic/courses/2026-autumn-is7003-english/` |
| 正在做的项目 | 建 `dev` 项目 | `dev/academic/paper-1-rod-movement/` |
| 一组参考书 | 建集合文件夹 | `files/reference/books/` |
| 一个空文件夹 | 删掉 | — |
| 文件夹里只有一个文件夹 | 拍平 | — |
| 需要第四层 | 改放 `dev`，或把类型写进文件名 | — |

### 竞赛和教学

竞赛和教学都是活动类型，不是责任区。活跃时放 `dev` 的对应 area，结束后把记录放进 `files` 的集合。不要新建 `dev/competitions/` 或 `dev/teaching/` 顶层区。

竞赛项目：

```
dev/academic/robocup-2027/
├── README.md
├── src/
├── assets/
├── output/
└── scratch/

files/academic/competitions/2027-robocup/
├── README.md
├── submission-2027-robocup.pdf
├── report-2027-robocup.pdf
├── certificate-2027-robocup.pdf
└── slides-2027-robocup.pdf
```

- 学术竞赛放 `dev/academic`；个人兴趣竞赛放 `dev/personal`；客户或雇主竞赛放 `dev/work`。
- 只有提交材料、没有持续开发，直接在 `files/academic/competitions/2027-robocup/`，不建 `dev` 项目。
- 竞赛代码如果是别人的上游仓库，放 `dev/contributions`；自己拥有的放 `academic` 或 `personal`。

教学项目：

```
dev/academic/course-is7003/
├── README.md
├── src/
├── assets/
└── output/

files/academic/courses/2026-autumn-is7003-english/
├── README.md
├── handout-01-course-overview.pdf
├── slide-01-introduction.pdf
└── assignment-01-summary.pdf
```

- 备课、改课件、出题是项目，放 `dev/academic/course-<id>/`。
- 定稿材料是集合，放 `files/academic/courses/<year>-<season>-<id>-<name>/`。
- 学生名单、成绩、邮箱、特殊情况放 `hub:/private/teaching/<term>-<id>/`，不进 `files`、不进 Git、不同步到办公室设备。
- 教学项目的立项、经费、报告放 `files/academic/administration/`。

## 4. 项目内部

最小结构，按需增加，不预建空目录：

```
<project>/
├── README.md        # 必需；状态、下一步、链接
├── journal/         # 可选；YYYY-MM-DD/ 每天一个目录
├── src/             # 正本：论文源文件、代码、笔记
├── assets/          # 小型输入：图、表、<10 MB 的数据
├── output/          # 生成物；可随时删除；不进 Git
├── scratch/         # 草稿与 Agent 临时文件；7 天 TTL；不进 Git
└── AGENTS.md        # 可选；给 Agent 的边界
```

### README 是唯一入口

```markdown
---
status: active          # active | paused | done
area: academic
created: 2026-11-17
next: 2026-11-24 完成第 3 节初稿
repo: git@github.com:johanvx/paper-1.git
data: hub:/data/paper-1
---

# Paper 1: control-rod movement

## 目的
一段话：产出是什么，为什么现在做。

## 状态
- 已完成：
- 卡在：

## 下一步
- [ ] 一个可以在 10 分钟内开始的动作

## 链接
- 日志：`journal/INDEX.md`
- 数据：`hub:/data/paper-1`
```

`next` 是这套系统的开关。没有 `next` 的项目在周五归档；`next` 过期的项目在周五要么改期，要么归档。

上游 fork 的 README 属于上游，不要加 front matter。把模板复制成 `PROJECT.md`，写 `status` 和 `next`。`fs-audit.py` 认 `README.md` 和 `PROJECT.md` 两份。

### journal 是唯一的日常记录

- 一天一个目录：`journal/2026-11-17/`。
- 里面放 `session-notes.md`；需要时放 `week-plan.md`、`friday-review.md`。
- 每个项目一份 journal。不要建全局日报。
- 哪天做哪个项目，就写哪个项目的 journal。一天跨两个项目，就写两处，每处三行。
- `journal/INDEX.md` 每天一行，周五更新。
- journal 只追加，不改历史。更正另起一行。
- 模板在 `files/templates/` 或控制室的 `templates/`。复制后填写，不改模板本身。

历史日志不搬。迁移时保留原样；新日志按新规则写。

### 四个工作目录

| 目录 | 生命周期 | 规则 |
| --- | --- | --- |
| `scratch/` | 7 天 | 草稿、Agent 临时文件；周五清空；有用的提升到 `src/` 或 `assets/` |
| `output/` | 到交付为止 | 生成物；可随时重建；不进 Git |
| `src/` | 项目生命周期 | 正本；只放人确认过的内容 |
| `assets/` | 项目生命周期 | 小型输入；单个小于 10 MB；大文件放 `hub:/data` |

大数据的 `data/` 不进 Git。仓库里放 `data/README.md`，写来源、校验和、获取命令。

交付物定稿后进 `files` 的对应类别（论文 PDF、报告、幻灯片），源文件留在 `src/`。`output/` 只放临时生成物。

`scratch/` 不是“以后可能有用”的仓库。7 天不碰，就是没用。

## 5. 生命周期

| 状态 | 位置 | 进入条件 | 离开条件 | 动作 |
| --- | --- | --- | --- | --- |
| 捕获 | `inbox` | 文件到达 | 分类 | 归档、提升、删除 |
| 活跃 | `dev` | 有未来的 `next` | 完成，或 `next` 过期 30 天 | 留在 dev 或归档 |
| 暂停 | `dev` | 有恢复日期，写在 `next` | 恢复，或 `next` 过期 30 天 | 过期归档 |
| 完成 | `dev` | 产出交付 | 当周 | 归档 |
| 归档 | `archive` | 没有有效 `next` | 出现新 `next` | 移回 dev |
| 记录 | `files` | 不再编辑 | 过时 | 归档或删除 |

**归档触发**，满足任一条：

- 产出已交付，且没有后续维护。
- `next` 为空。
- `next` 过期超过 30 天。
- 项目被新方案取代，且旧方案只需留存。

**不归档**：还有未来 `next` 的项目，哪怕很慢。还在等外部回复的项目，`next` 写成“等 X 回复，检查日期”。

### 归档协议

1. 数据先归位：不可再生的 `data/` 移到 `hub:/data/<project>`；`output/`、`scratch/` 可删。
2. `git status` 干净，`git push` 完成。
3. 打 tag：`git tag archive/YYYY-MM-DD`。
4. README 改为 `status: done` 或 `paused`，写结果和恢复方法。
5. 加 `ARCHIVED.md`：日期、原因、数据位置、恢复步骤。
6. 整个目录移到 `hub:/archive/dev/<area>/<name>/`。
7. 在 `hub:/archive/INDEX.md` 加一行。

从笔记本归档时，用 `rsync` 传到中枢，校验后再删本地。中枢离线就等周五，不硬做。

### 复活协议

1. 从 `hub:/archive/...` 移回 `~/dev/<area>/<name>/`。
2. README 改为 `status: active`，写新的 `next`。
3. 打 tag：`git tag reactivated/YYYY-MM-DD`。
4. `ARCHIVED.md` 改名 `HISTORY.md`，保留记录。

### 删除

归档不是删除。删除只针对：

- 缓存、`output/`、7 天以上的 `scratch/`。
- 确认的重复件。
- 已被取代、且已提交的草稿。
- 空目录。

删除用废纸篓，每月清空一次。记录、journal、README、归档不删。税务、合同、学历这类记录按外部要求保留；没有要求的，一年未用可归档，不删除。

## 6. 一份正本

**正本属于维护它生命周期的项目。** 谁负责更新，谁持有正本；其他项目只放指针。

| 情况 | 做法 | 不做 |
| --- | --- | --- |
| 一篇参考论文被三个项目引用 | `files/reference/papers/` 一份，Zotero 链接；各项目 `refs.md` 写路径 | 每个仓库复制一份 |
| 两个项目共用一个代码库 | 独立仓库，包管理或 submodule 引版本 | 复制粘贴 |
| 论文和幻灯片共用一张图 | 图的正本在论文仓库；幻灯片引用或导出 | 两处都可编辑 |
| 投稿包 | `output/submission-YYYY-MM-DD/` 生成；README 写源提交 | 直接编辑投稿包 |
| iPad 要读同一份文档 | 导出 PDF 到 `files/` 或 Zotero；只读 | 两边都改 |
| 两个项目确实要分叉 | 改名，README 记录来源和分叉日期 | 同名两份 |

复制只在两种情况下允许：只读导出；一次性交付包。其余情况用指针或分叉。

指针怎么写：项目根 `refs.md`，一行一个。

```
- Lux 2001：files/reference/mc/lux-2001.pdf — 第 3 章方法
- paper-1 的图 2：dev/academic/paper-1/assets/fig2.pdf
```

不要用符号链接跨设备。Windows 的 junction、macOS 的 alias、Linux 的 symlink 行为不同，Syncthing 和 Git 也不保证保留。用文本指针，或者让脚本去取。

**两份都可编辑，就是分叉。** 分叉不丢人，丢人的是两份同名、不知道哪份新。分叉时改名、记录来源、在 README 写“以哪份为准”。

## 7. 时钟

### 每天关机，5 分钟

- 写 journal 三行：做了什么、卡在哪、明天第一步。
- 桌面、下载、截图里的散落文件，全部移进 `~/inbox`。
- 要离开这台设备：提交、推送。

### 每周五，10 分钟

放在现有周五复盘的最后，或单独一个 10 分钟块。不要另起一个仪式。

1. **inbox 清零**（4 分钟）：`~/inbox`、下载、桌面、iPad 暂存区。每个东西：归档、提升、删除。
2. **项目过一遍**（3 分钟）：跑 `fs-audit.py`。每个活跃项目确认 `next`；没有 `next` 或 `next` 过期 30 天的归档；脏仓库提交推送。
3. **清理**（2 分钟）：删 7 天以上的 `scratch/`；清 `output/`；解决同步冲突。
4. **备份**（1 分钟）：最近快照小于 48 小时；磁盘剩余大于 15%。

### 每月第一个周五，15 分钟

- 去重：`files` 里同名或同内容的文件。
- 删除：缓存、旧下载、空目录、废弃草稿。
- 归档：过期的课程、旅行、行政年度。
- private：确认没有副本跑到其他设备。
- 备份：`restic check` 快检；看磁盘。

### 每季度，30 分钟

- 归档复盘：有该复活的项目吗？有该删除的归档吗？
- 保留策略：`restic forget --prune`。
- 设备审计：哪些设备有什么；移除不用的同步目录；撤销旧密钥。
- 恢复演练：随机恢复一个文件和一个仓库到 `/tmp`，验证后删除。
- 异地副本：移动硬盘轮换到另一个地点。

### 事件触发

| 事件 | 动作 |
| --- | --- |
| 新项目 | 从模板建目录、`git init`、写 README、第一条 journal |
| 项目结项 | 当周走归档协议 |
| 换设备 | 旧设备提交推送、同步完成、移除授权、擦除 |
| 磁盘低于 15% | 清缓存和 `scratch/`；把归档和参考移到中枢；仍不够就删重复件 |
| 同步冲突 | 一周内解决；保留与最新 journal 一致的那份 |
| 收到新 deadline | 更新 `next`；需要时从归档复活 |

## 8. Agent 工作区

Agent 产出多、命名乱、清理难。规则只有三件事：在哪工作、能写哪里、产出怎么提升。

### 在哪工作

- Agent 的当前目录必须是项目根，或该项目的一个 worktree。不能是 `~`、`~/files`、`~/inbox`，也不能是多个项目的父目录。
- 一个项目同时只跑一个 Agent。要并行，用 `git worktree`：`.worktrees/<branch>/`，加进 `.gitignore`。
- 跨仓库任务：建 `~/dev/experiments/ws-YYYY-MM-DD-<task>/`，里面放 `TASK.md`、克隆或 worktree、`output/`。14 天 TTL，周五删。

### 工具默认目录

Claude Code、Codex、DSH、Kimi、Pi、Antigravity CLI 都会在 `~/Documents` 或 `~/.<tool>` 下建会话目录。那些是缓存，不是文件。

- 启动时把工作目录设到项目根。
- 工具强制建默认目录时，把要留的产出在会话结束前复制到项目 `output/`。
- 不要让 `~/Documents/Codex/2026-11-16` 变成第二个 inbox。
- DSH 的 `default-workspace` 只做临时试验；正式工作从项目根启动。
- Pi 的会话存在 `~/.pi/agent/sessions/`，Antigravity CLI 的会话与 brain 数据存在 `~/.gemini/antigravity-cli/`。在项目根启动 `pi` 或 `agy`，审查一份产出就在那里做，不要为了“看代码”把 cwd 设到 `~`。
- 云端 Agent 的工作区是临时环境：只把产出拉回项目 `output/`，不要在云端留唯一副本。

### 能写哪里

| 位置 | 权限 |
| --- | --- |
| `scratch/`、`output/` | 自由写 |
| `src/`、`assets/`、`README.md` | 人确认后写 |
| `journal/` | 只能人写；Agent 可以建议内容 |
| `~/files`、`~/archive`、`~/private` | 禁止 |
| 其他项目 | 禁止 |

Agent 不许直接改 README 的 `next`，也不许写 journal。它写 `output/` 和 `scratch/`，人看过再提升。提升时提交信息注明来源，例如 `feat: add fig 3 (agent draft, reviewed)`。

### 产出怎么提升

- Agent 的交付物先到 `output/`；中间草稿留在 `scratch/`。
- 人确认后，移到 `src/` 或 `assets/`，提交。
- 不要保留整段对话。要留，就在 `journal/YYYY-MM-DD/session-notes.md` 写五行：任务、结论、改了哪些文件、没解决什么、下一步。
- 工具自己的状态目录（`~/.claude`、`~/.codex`、`~/.dsh`、`~/.pi/agent`、`~/.gemini/antigravity-cli`、`~/Documents/Codex`）是应用数据，不是文件。不要纳入 `files` 管理。只备份不可再生的会话；导出目录设到 `~/inbox`。Pi 的会话默认在 `~/.pi/agent/sessions/`，可加 `sessionDir` 改到外部盘。

### 项目里的 AGENTS.md

每个项目根放一份 `AGENTS.md`，写：先读什么、能改什么、怎么构建、怎么测试、禁止什么。Antigravity CLI 与 Pi 都会自动读取 `AGENTS.md`（Claude Code 的 `CLAUDE.md` 可以指向它，或内容相同）。全局规则放 `~/dev/personal/agentic`，项目规则放项目里。

## 9. 多设备

### 角色

| 设备 | 角色 | 有什么 | 没有什么 |
| --- | --- | --- | --- |
| 住处 Windows（中枢） | 存储、备份、private、archive | 全部 | 不做日常编辑 |
| MacBook | 主创作 | `dev`、`files`（不含 private）、`inbox` | archive、private |
| 办公室 Windows | 办公 | 工作仓库、选定的 `files` | private、archive、个人文件 |
| 办公室 Linux | 开发、实验 | `dev`、选定 `files` | private、archive |
| iPad | 采集、阅读 | Reminders、iCloud 暂存、Zotero | 正本文件 |
| 移动硬盘 | 离线副本 | restic 副本 | 不作为唯一副本 |

办公室设备如果禁止安装 Syncthing 或 Tailscale，退化为 Git 加按需下载。不要把 private 或个人信息放上去。

iPhone 和 iPad 一样，只做采集与阅读，不接正本。iPad 要读 `files` 里的某一篇，用 Files app 连 SMB，或导出 PDF；读完不留在本地。

集群、云端、借用的机器都是临时环境：代码从 Git 克隆，结果带回 `dev` 或 `hub:/data`；不在那里留唯一副本。

### 同步矩阵

| 内容 | 方式 | 说明 |
| --- | --- | --- |
| `dev` 文本与代码 | Git | GitHub 或本地服务器；每仓库至少一个远程 |
| `files` | Syncthing | 中枢全量；笔记本按需；办公室忽略 `personal/` |
| `inbox` | Syncthing | 小文件夹，快速同步 |
| `archive` | 不同步 | 只在中枢；SMB 按需（见 `smb.md`） |
| `private` | 不同步 | 只在中枢；SMB 只读（见 `smb.md`） |
| 大数据 | 不同步 | `hub:/data`；仓库只留读取脚本和校验和 |

**Syncthing 不是备份。** 删除会同步。备份靠 restic 快照。

Syncthing 的安装和第一次设置见 `syncthing.md`。第一周只同步 `inbox`，通过后再同步 `files`。

### 冲突

- Git：开工前 `pull --rebase`；小步提交；不 force-push 共享分支；冲突当天解决。
- Syncthing：开 staggered versioning；冲突文件移到 `~/inbox` 顶层，文件名加 `conflict-`；周五解决，不静默删除。
- Office 文件：同一时间只在一台设备编辑；换设备前关闭文件；冲突时按修改时间和 Syncthing 版本比对。
- 同名不同大小写：macOS 不区分，Linux 区分。不要制造只差大小写的名字。

### 跨平台命名

- 目录：ASCII、小写、连字符；新目录不用空格。
- 禁止字符：`< > : " / \ | ? *`；结尾不能是点或空格。
- 保留名：`CON`、`PRN`、`AUX`、`NUL`、`COM1` 到 `COM9`、`LPT1` 到 `LPT9`。
- 文件名目标小于 60 字符，目录名小于 80，路径总长小于 180。
- 换行：`.gitattributes` 写 `* text=auto eol=lf`；Windows 的 `.bat`、`.ps1` 用 CRLF。
- 忽略文件：`.DS_Store`、`Thumbs.db`、`desktop.ini`、`~$*`、`.~lock.*#`。

### 离开设备前

1. `git status` 干净。
2. `git push` 完成。
3. Syncthing（如果使用）显示“最新”。
4. 没有需要带走、却只在本机的分支或文件；`scratch/`、`output/` 不算。

这四条做不到，就不要在同一项目上换设备。

## 10. 备份与 private

### 3-2-1

- 三份：工作设备、中枢备份盘、异地移动硬盘。
- 两种介质：内置盘加外置盘。
- 一份异地：季度轮换。
- Git 远程是第四份，但只覆盖已提交的文本。

### restic

安装、初始化、备份、保留、恢复和自动运行见 `restic.md`。

- 中枢把 `files`、`inbox`、`archive`、`private` 和不可再生的 `data` 备份到外置盘。
- MacBook 把 `dev`、`Zotero` 备份到中枢；`files`、`inbox` 已由 Syncthing 汇总，不重复。
- 其他设备按需；`dev` 有 Git 远程，至少保证推送。
- Zotero 数据目录纳入 restic；不要放进 Syncthing 或 iCloud。PDF 在 `files/reference/papers`，不进 Zotero storage（临时 promote 的除外）。
- 排除：`scratch/`、`output/`、`.venv`、`node_modules`、`target/`、`.pixi`、`_site`、`__pycache__`、`.stversions`。
- 保留：14 日、8 周、12 月、3 年。
- 每周看最近快照；每月 `restic check`；每季恢复演练。
- 密码放 `pass`，另有一份纸质副本。`pass` 不在本文范围。

### private

- 只在中枢：`hub:/private`，BitLocker（家庭版用 VeraCrypt 容器）加密，独立 restic 仓库。
- 放：身份、护照、签证、财务、税务、合同、保险、医疗、法务。
- 不放：还在编辑的研究数据。那类东西放 `dev` 的私有仓库，靠仓库权限和磁盘加密保护。
- 其他设备只通过 Tailscale（不可用时 WireGuard）加 SMB 只读访问，不在本地长期保留。共享和挂载见 `smb.md`。
- 临时复制到笔记本，必须放在加密卷，用完删除并清空废纸篓。

### 恢复

- 丢文件：`restic restore latest --target /tmp/restore --include <path>`。验证后拷回。
- 新设备：装 Git、Syncthing、restic、Tailscale；克隆仓库；同步 `files`；private 只在中枢恢复。
- 中枢损坏：用笔记本的工作副本、Git 远程、异地硬盘重建。先恢复，再查原因。
- 设备丢失：撤销 SSH 和 GitHub 密钥；远程擦除；从备份恢复；记录事件。

## 11. 迁移

迁移分六步：备份、立四区、搬控制室、规范 dev、收 files、建中枢。详细命令和验收清单见原目录的 `migration.md`；它不在本技能内。

- 先备份，再动文件。
- 先清磁盘，至少留出 30 GiB。
- 每步只动一个目录，搬完核对数量。
- 四周内不新建项目，不改规则。

第一周只做三件事：建 `~/inbox` 并倒入现有 inbox；把现有控制室搬进 `dev`；周五跑 10 分钟清单。中枢和 Syncthing 第二周再建，先只同步 `inbox`。

原目录的 `migration.md` 是把当前这台机器搬进规则的附录，不在本技能内，也不是规则的前置条件。新机器从第 0 节开始即可。

## 12. 最后一条规则

这套规则的目标是让你少想文件。连续用四周，不改规则。每周五只记录一个失败点，最多改一条。四周后如果还有规则从未用上，删掉它。
