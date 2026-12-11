# 命名：文件和文件夹

## 两条总则

1. **显示名与路径名分开。** 显示名给人看，可以有中文、空格、括号、大写（写在 README、笔记或 Zotero 字段里）；路径名给文件系统、Git、Syncthing 和脚本看，只允许小写 ASCII 与连字符。
2. **用工具执行，不靠人脑死背。** 用 `fs.py slug` 生成路径名，用 `fs.py doctor --check-naming` 检查违规路径。

```bash
SKILL="<file-system 技能目录绝对路径>"
uv run --no-project "$SKILL/scripts/fs.py" slug "[Lux, 2001] Monte Carlo Particle Transport Methods.pdf"
# lux-2001-monte-carlo-particle-transport-methods.pdf
```

| 你的可读写法 | 保留在哪里 | 路径名 |
| --- | --- | --- |
| `[First Author, Year] Title` | README 阅读清单、笔记（Zotero Title 保持真实标题） | `surname-year-shorttitle.pdf` |
| `[Year Season] ID-Name` | 课程 README 标题 | `year-season-id-shortname/` |

---

## 字符集与大小写

只允许：

```text
a-z  0-9  -  .
```

- `.` 只用于扩展名（含 `.tar.gz` 等复合后缀），不用于词与词之间。
- 目录、文件名、缩写和扩展名一律小写（`is7003`、`openmc`、`.pdf`）；缩写只在文档内容里大写。
- 词间用单个连字符 `-`，不用空格、下划线、连续连字符；不以点、空格或连字符开头或结尾。
- 不要在同目录制造只差大小写的两个名字（macOS/Windows 不区分，Linux 区分）。
- **工具例外保持原样**：`README.md`、`PROJECT.md`、`AGENTS.md`、`CLAUDE.md`、`ARCHIVED.md`、`HISTORY.md`、`TASK.md`、`CATALOG.md`、`LICENSE`、`Makefile`、`Dockerfile`、`CMakeLists.txt`、`.gitignore`、`.gitattributes`。语言要求的源码文件（如 Python 模块 `my_module.py`）遵循语言习惯。

---

## 非法字符与替换表（与 `scripts/fs.py slug` 一致）

Windows 禁止 `< > : " / \ | ? *`、控制字符 0–31、结尾点/空格，以及保留名 `CON PRN AUX NUL COM1..COM9 LPT1..LPT9 CONIN$ CONOUT$`（即使带扩展名也不行）。

`fs.py slug` 内置了以下替换规则：

| 原字符 | 替换 | 例子 |
| --- | --- | --- |
| 空格、`_`、`,`、`;`、`:`、`/`、`\`、`\|` | `-` | `Lux, 2001` → `lux-2001` |
| 大写 | 小写 | `Paper` → `paper` |
| `'` `"` `’` `“` `”` `…` | 去掉 | `O'Brien` → `obrien` |
| `[` `]` `(` `)` `{` `}` `<` `>` `?` `*` | 去掉或 `-` | `[Lux]` → `lux` |
| `C++` / `C#` / `F#` / `.NET` | `cpp` / `csharp` / `fsharp` / `dotnet` | `C++` → `cpp` |
| `&` / `@` / `%` / `#` / `+` | `and` / `at` / `pct` / `no` / `plus` | `#3` → `no-3`，`50%` → `50-pct` |
| `×` / `μ` / `°` / `±` / `→` | `x` / `u` / `deg` / `plus-minus` / `to` | `30°` → `30-deg` |
| `–` `—` | `-` | `a–b` → `a-b` |
| 变音符号 | ASCII | `Müller` → `muller` |
| 中文、日文、韩文 | 先翻译或写拼音 | `第一外国语` → `english` |

> 若输入全为中文，`fs.py slug` 会返回非零退出码并提示先翻译或写拼音，不会静默输出空字符串。

为什么路径不用中文：macOS 用 NFD，Linux 用 NFC，Windows 又有不同编码行为；非 ASCII 路径在跨平台同步、Git 和压缩包里容易产生“看起来一样、实际两份”的幽灵冲突。

---

## 长度、日期与状态词

- 文件名目标 ≤ 60 字符，目录名 ≤ 80，完整路径 ≤ 180（给 Windows `MAX_PATH=260` 留余量）。
- 日期一律 `YYYY-MM-DD`；学期用 `YYYY-season`（固定 `spring` / `summer` / `autumn` / `winter`，不混用 `fall`）；年度集合用 `YYYY`。
- **禁用状态词**：`final`、`new`、`old`、`copy`、`backup`、`v2`、`(1)`、`最新`、`最终`、`修改版`。版次/卷号/班号不是版本状态，可用 `-2ed`、`-vol-1`、`-sec01`。
- 同目录重名用有意义的限定词或 `-a` / `-b`，不用 `(1)`。
- 序号用两位零填充（`01`、`02`），保证字典序稳定。

---

## 常见命名模式（区分“独立文件”与“事件文件夹内”）

为了避免前缀顺序冲突，只记住一条：**独立存放时日期前置（按时间排序）；装在事件/课程文件夹内时类型前置（按角色分组）**。

| 场景 | 模式 | 例子 |
| --- | --- | --- |
| 独立有日期文件（报告/收据/记录） | `YYYY-MM-DD-subject-type.ext` | `2026-11-17-group-meeting-slides.pdf`、`2026-10-15-bookstore-receipt.pdf` |
| 事件文件夹内（会议/竞赛） | `<type>-<subject>.ext` | `paper-rod-movement.pdf`、`slides-rod-movement.pdf`、`receipt-2026-10-15-registration.pdf` |
| 课程文件夹内 | `<type>-nn-subject.ext` | `handout-01-overview.pdf`、`slide-05-paraphrase.pdf`、`assignment-02-summary.pdf` |
| 文献 PDF（`files/reference/papers/` 平铺） | `surname-year-shorttitle.pdf` | `lux-2001-monte-carlo-transport.pdf` |
| 书籍 / 学位论文 | `surname-year-shorttitle.pdf` | `alley-2018-craft-scientific-writing.pdf` |
| 标准 / 手册 | `org-number-year.pdf` / `vendor-product-manual.pdf` | `ieee-754-2019.pdf`、`keysight-34461a-manual.pdf` |
| 独立出版物（`files/academic/publications/`） | `year-venue-shorttitle.pdf` | `2027-ane-rod-movement.pdf` |
| 会议事件文件夹 | `year-acronym/`（冲突时加 `-city`） | `2026-corphy/`、`2026-abc-shanghai/` |
| 课程文件夹 | `year-season-id-shortname/` | `2026-autumn-is7003-english/` |
| 图表 | `fig-nn-subject.ext` / `tab-nn-subject.csv` | `fig-03-rod-position-vs-time.pdf` |
| 正式项目 | `dev/<area>/<project>/` | `dev/academic/paper-1-rod-movement/` |
| 轻量试验 / 多仓工作区 | `dev/labs/YYYY-MM-<slug>/` / `ws-YYYY-MM-DD-<slug>/` | `dev/labs/2026-12-openmc-bench/` |
| 集中日志 | `<log_dir>/YYYY/YYYY-MM-DD.md` | `2026/2026-12-11.md` |

### 关键边界提醒

- **学生成绩与名单**：属于敏感数据，放 `private/teaching/<term>-<id>/`，**不放进 `files/academic/courses/`**。
- **财务、税务、合同**：放 `private/finance/` 或 `private/legal/`；仅会议/差旅报销相关票据副本可放对应事件文件夹或 `private/`。
- **文献目录保持平铺**：`files/reference/papers/` 下不按学科或作者建子目录，分类交给 Zotero。
- **单复数**：集合用复数（`conferences`、`courses`、`papers`、`books`），单个事件与不可数概念用单数（`2026-corphy`、`reference`、`work`、`private`）。

---

## 改旧文件原则

- 新文件严格遵守，旧文件不为了改名而改名。
- 迁移、归档或周五 `triage` 时顺手整理；不要批量重命名正在被 Git、Zotero 或 Syncthing 引用的文件（先停同步、再改名、再刷新链接）。
