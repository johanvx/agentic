# 命名：文件和文件夹

## 两条总则

**显示名和路径名分开。** 显示名给人看，可以中文、空格、括号、大写。路径名给系统和同步工具看，只能小写 ASCII 和连字符。

**固定的是模式，不是每个字。** 你不需要背一张表；先选模式，再按字符规则替换。

你的两个想法保留为显示格式：

| 你的想法 | 显示名 | 路径名 |
| --- | --- | --- |
| `[First Author, Year] Title` | README 阅读清单、笔记；Zotero Title 保持真实标题 | `surname-year-shorttitle.pdf` |
| `[Year Season] ID-Name` | 课程 README 的标题 | `year-season-id-name/` |

## 路径字符集

只允许：

```
a-z  0-9  -  .
```

- `.` 只用于扩展名，不用于词与词之间。
- 目录和文件名都用小写。
- 词与词之间用一个连字符，不用空格，不用下划线。
- 不用连续两个连字符。
- 不以连字符、点、空格开头或结尾。

例外：工具要求的文件名保持原样。`README.md`、`AGENTS.md`、`LICENSE`、`Makefile`、`Dockerfile`、`CMakeLists.txt`、`.gitignore`、`.gitattributes`。

代码里语言要求的名字可以保留，例如 Python 的 `my_module.py`；文档和路径用连字符。

## 大小写

- 路径全部小写。`Paper/`、`Report.PDF`、`IS7003/` 都不行。
- 扩展名小写：`.pdf`、`.md`、`.csv`、`.typ`、`.png`、`.jpg`、`.docx`、`.xlsx`、`.pptx`。
- 缩写在小写路径里也小写：`is7003`、`hpc`、`mc`、`openmc`、`pdf`。
- 缩写只在内容里大写：`IS7003`、`HPC`、`MC`、`OpenMC`。
- 不要用只差大小写的两个名字。macOS 和 Windows 不区分，Linux 区分。

## 非法字符

Windows 明确不允许：

```
< > : " / \ | ? *
```

控制字符 0–31 也不行。结尾不能是点或空格。

Windows 保留名，即使加扩展名也不行：

```
CON PRN AUX NUL COM1..COM9 LPT1..LPT9 CONIN$ CONOUT$
```

跨平台还要避开这些。它们不一定非法，但会在 shell、URL、脚本、压缩包里出问题：

```
空格 _ & + @ % # , ; ' " ( ) [ ] { } = $ ! ` ^ ~
```

替换表：

| 原字符 | 替换 | 例子 |
| --- | --- | --- |
| 空格 | `-` | `Monte Carlo` → `monte-carlo` |
| 大写 | 小写 | `Paper` → `paper` |
| `_` | `-` | `paper_1` → `paper-1` |
| `&` | `and` | `R&D` → `r-and-d` |
| `+` | `plus` 或具体词 | `C++` → `cpp` |
| `@` | `at` | `x@y` → `x-at-y` |
| `%` | `pct` | `50%` → `50-pct` |
| `#` | `no` | `#3` → `no-3` |
| `,` `;` `:` | `-` | `Lux, 2001` → `lux-2001` |
| `[` `]` `(` `)` `{` `}` | 去掉或 `-` | `[Lux]` → `lux` |
| `'` `"` | 去掉 | `O'Brien` → `obrien` |
| `/` `\` 竖线 | `-` | `A/B` → `a-b` |
| `<` `>` `?` `*` | 去掉 | `What?` → `what` |
| `–` `—` | `-` | `a–b` → `a-b` |
| `…` | 去掉 | |
| 变音符号 | ASCII | `Müller` → `muller`，`Gödel` → `godel` |
| 中文、日文、韩文 | 翻译或拼音 | `第一外国语` → `english` |
| emoji | 去掉 | |
| `×` | `x` | |
| `μ` | `u` | |
| `°` | `deg` | |
| `±` | `plus-minus` | |
| `→` | `to` | |

中文目录不是绝对不能用，而是不要用。macOS 用 NFD，Linux 用 NFC，Windows 又是另一套；中文和重音字符在同步、Git、压缩包里会出现“看起来一样、实际两个”的文件。内容可以用中文，路径不要。

## 长度、日期、版本

- 文件名单段不超过 60 个字符，目录名不超过 80。
- 完整路径不超过 180 个字符。Windows 的 MAX_PATH 是 260，留余量。
- 具体日期用 `YYYY-MM-DD`；学期用 `YYYY-season`；年度集合用 `YYYY`。不用 `2026.11.17`、`11-17-2026`、`Nov17`。
- 不用 `final`、`new`、`old`、`copy`、`backup`、`v2`、`(1)`、`最新`、`最终`、`修改版`。版次、卷号、班号不是版本状态，可以用：`-2ed`、`-vol-1`、`-sec01`。
- 版本交给 Git tag、`output/` 的日期，或数据校验和。文件名里不要放版本状态。
- 同一目录重名，用 `-a`、`-b` 或一个有意义的限定词；不用 `(1)`。

## 通用模式

| 场景 | 模式 | 例子 |
| --- | --- | --- |
| 有日期的东西 | `date-type-subject.ext` | `2026-11-17-group-meeting-slides.pdf` |
| 文献 | `surname-year-shorttitle.ext` | `lux-2001-monte-carlo-transport.pdf` |
| 课程 | `year-season-id-shortname/` | `2026-autumn-is7003-english/` |
| 图表 | `type-nn-subject.ext` | `fig-03-rod-position-vs-time.pdf` |
| 出版物 | `year-venue-shorttitle.ext` | `2027-ane-rod-movement.pdf` |
| 项目 | `dev/<area>/<project>/` | `dev/academic/paper-1-rod-movement/` |

## 常见类型

| 类型 | 模式 | 例子 |
| --- | --- | --- |
| 文献 PDF | `surname-year-shorttitle.pdf` | `lux-2001-monte-carlo-transport.pdf` |
| 书 | `surname-year-shorttitle.pdf` | `alley-2018-craft-scientific-writing.pdf` |
| 标准 | `org-number-year.pdf` | `ieee-754-2019.pdf` |
| 手册 | `vendor-product-manual.pdf` | `keysight-34461a-manual.pdf` |
| 学位论文 | `surname-year-phd-thesis.pdf` | `doe-2027-phd-thesis.pdf` |
| 期刊论文记录 | `year-venue-shorttitle.pdf` | `2027-ane-rod-movement.pdf` |
| 会议论文 | `year-venue-shorttitle.pdf` | `2026-corphy-rod-movement.pdf` |
| 会议事件文件夹 | `year-acronym` 或 `year-acronym-city` | `2026-corphy/` |
| 竞赛项目 | `dev/<area>/<name>/` | `dev/academic/robocup-2027/` |
| 竞赛记录 | `files/<area>/competitions/year-name/` | `files/academic/competitions/2027-robocup/` |
| 教学项目 | `dev/academic/course-id/` | `dev/academic/course-is7003/` |
| 课程文件夹 | `year-season-id-shortname/` | `2026-autumn-is7003-english/` |
| 课程讲义 | `handout-nn-subject.pdf` | `handout-03-academic-writing.pdf` |
| 课程幻灯片 | `slide-nn-subject.pdf` | `slide-05-paraphrase.pdf` |
| 作业 | `assignment-nn-subject.pdf` | `assignment-02-summary.pdf` |
| 图 | `fig-nn-subject.ext` | `fig-03-rod-position-vs-time.pdf` |
| 表 | `tab-nn-subject.csv` | `tab-02-convergence.csv` |
| 原始数据 | `date-project-sample-raw.csv` | `2026-11-17-mc-toy-sample-raw.csv` |
| 处理后数据 | `date-project-sample-processed.csv` | `2026-11-17-mc-toy-sample-processed.csv` |
| 会议记录 | `date-group-minutes.md` | `2026-11-17-group-minutes.md` |
| 报告幻灯片 | `date-event-slides.pdf` | `2026-11-17-group-meeting-slides.pdf` |
| 海报 | `date-event-poster.pdf` | `2026-11-27-review-poster.pdf` |
| 行政记录 | `date-issuer-type.pdf` | `2026-09-01-university-registration.pdf` |
| 收据 | `date-vendor-receipt.pdf` | `2026-10-15-bookstore-receipt.pdf` |
| 旅行文件夹 | `year-destination/` | `2026-japan/` |
| 照片 | `date-place-nnn.jpg` | `2026-10-03-kyoto-001.jpg` |
| 申请文件夹 | `year-organization-position/` | `2026-org-research-position/` |
| 项目 | `dev/<area>/<project>/` | `dev/academic/paper-1-rod-movement/` |
| 日志日 | `journal/date/` | `journal/2026-11-17/` |
| 归档 | 原路径 | `archive/dev/academic/paper-1/` |

数字用两位，`01`、`02`，排序才稳定。

## 文献

显示名保留 `[First Author, Year] Title`，放在 `README.md` 的阅读清单或自己的笔记里。不要把这个前缀写进 Zotero 的 Title 字段。Zotero 的 Title 只放真实标题，作者和年份放各自字段，引用样式会自动生成 `Author, Year`。想在 Zotero 里看这个形式，放 Short Title 或 Extra，不要放 Title。

路径名用 `surname-year-shorttitle.pdf`：

- 姓只取第一作者，ASCII。`Müller` → `muller`，`O'Brien` → `obrien`。
- 同姓同年，加名字首字母或 `-a`、`-b`：`j-smith-2026-...`、`smith-2026-...-a.pdf`。
- 标题取 3–6 个词，去掉冠词和介词，保留技术词。最长 40 个字符。
- 书加版次：`-2ed`；编著加 `ed-`；多卷加 `-vol-1`。
- 标准用机构加编号：`iso-12345-2020.pdf`。
- 组织作者用组织名：`iaea-2026-...`。

`files/reference/papers/` 保持平铺，不按作者建子目录。Zotero 负责分类，文件名负责稳定。

## 课程

显示名可以是 `[2026 Autumn] IS7003 第一外国语（英语）`，写在课程 `README.md` 里。

路径名用 `year-season-id-shortname/`：

```
2026-autumn-is7003-english/
```

- 季节只用 `spring`、`summer`、`autumn`、`winter`。不要混用 `fall`。
- 课程编号小写：`is7003`。
- 课程名用英文或拼音；中文放进 README。
- 同一门课多班，加 `-sec01`。

课程是 `files` 的集合，从 `files` 往下最多三层，所以不再分 `handouts/`、`slides/`、`assignments/`。用文件名前缀区分，全部平铺：

```
2026-autumn-is7003-english/
├── README.md
├── handout-01-course-overview.pdf
├── slide-01-introduction.pdf
├── assignment-01-summary.pdf
├── exam-01-midterm.pdf
└── grade-2026-11-17.csv
```

如果正在备课、要做多次修改，它在 `dev/academic/course-is7003/` 里是一个项目；定稿材料再进 `files`。

## 会议

事件文件夹默认 `year-acronym`：

```
files/academic/conferences/2026-corphy/
```

城市默认写事件 `README.md` 的 `city:`，不进文件夹名。只有同名同年冲突，或城市是官方名称的一部分，才加城市，顺序是 `year-acronym-city`：

- `2026-corphy` 默认
- `2026-abc-shanghai`、`2026-abc-berlin` 同名同年冲突
- 如果城市本来就是官方名称的开头，按官方名称写，例如 `2026-shanghai-transport-conference`，不要再重复城市

不要默认 `2026-shanghai-corphy`。事件标识在前，城市是限定词；城市优先会让同一会议系列在不同年份难以扫读。论文、PPT、海报、证书、收据平铺在事件文件夹，用 `paper-`、`slides-`、`poster-`、`certificate-`、`receipt-` 前缀。

## 你的两个想法

| 场景 | 你的写法 | 保留为 | 路径改成 |
| --- | --- | --- | --- |
| 文献 | `[Lux, 2001] Monte Carlo Particle Transport Methods` | README 阅读清单、笔记（不是 Zotero Title） | `lux-2001-monte-carlo-transport.pdf` |
| 课程 | `[2026 Autumn] IS7003 第一外国语（英语）` | 课程 README 标题 | `2026-autumn-is7003-english/` |

括号、逗号、空格没有丢，它们留在显示名里。路径只留小写字母、数字和连字符。

## 坏名字到好名字

| 坏 | 好 | 说明 |
| --- | --- | --- |
| `[Lux, 2001] Monte Carlo Particle Transport Methods.pdf` | `lux-2001-monte-carlo-transport.pdf` | 显示名保留，路径去括号、空格、逗号 |
| `IS7003-第一外国语（英语）` | `2026-autumn-is7003-english` | 课程路径；中文进 README |
| `Figure 3 (final).pdf` | `fig-03-rod-position-vs-time.pdf` | 类型前缀、零填充、去 `final` |
| `2026/11/17 组会 slides.pptx` | `2026-11-17-group-meeting-slides.pptx` | 日期前置，斜杠和空格替换 |
| `发票 2026.10.15 京东.pdf` | `2026-10-15-jd-receipt.pdf` | 日期 ISO，vendor，type |
| `Müller 2026 Gröbner Bases.pdf` | `muller-2026-grobner-bases.pdf` | 变音符号转 ASCII |
| `C++ 笔记.md` | `cpp-notes.md` | 符号映射，中文翻译 |
| `paper-final-v2-REALLY.pdf` | `2026-11-17-paper-1-draft.pdf` | 不用 `final`、`v2`；日期和目录表达状态 |
| `新建文件夹 (2)` | `inbox` 或项目名 | 不用系统默认名 |
| `README (1).md` | 合并，不要副本 | 不用 `(1)` |

## 一个 slug 工具

技能目录的 `scripts/slug.py` 把标题转成安全路径。当前目录是用户项目时，用技能目录的绝对路径（Agent 会在技能清单里给出；本机是 `$HOME/dev/personal/agentic/skills/file-system`）：

```bash
SKILL="$HOME/dev/personal/agentic/skills/file-system"
python3 "$SKILL/scripts/slug.py" "[Lux, 2001] Monte Carlo Particle Transport Methods.pdf"
# lux-2001-monte-carlo-transport-methods.pdf
```

它做小写、去变音符号、替换标点、保留扩展名。它不替你翻译中文，也不替你判断 `fig-03` 还是 `final`。中文会变成空，先翻译或写拼音。

## 改旧文件

- 新文件按这套规则。旧文件不为了改名而改名。
- 迁移、归档、整理 `files` 时顺手改；改完在 README 或 journal 记一行。
- 归档保持原路径和原名，不重命名；`ARCHIVED.md` 记录来源。
- 不要批量重命名正在被 Git、Zotero、Syncthing 引用的文件；先停同步，再改，再让链接重新解析。

## 检查清单

- [ ] 全部小写 ASCII，词之间一个连字符
- [ ] 没有空格、下划线、括号、逗号、中文、emoji
- [ ] 不是 Windows 保留名，结尾不是点或空格
- [ ] 日期是 `YYYY-MM-DD`
- [ ] 没有 `final`、`new`、`old`、`copy`、`v2`、`(1)`
- [ ] 单段不超过 60，路径不超过 180
- [ ] 显示名在 README 或笔记，不在路径，也不在 Zotero Title
- [ ] 同目录没有只差大小写的名字
