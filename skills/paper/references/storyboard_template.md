# Manuscript Outline Template (ANE / PNE)

`paper/outline.md` is a decision-ready **2–3 page advisor blueprint** (single-spaced, ~1,000–1,500 English words or ~1,800–2,500 Chinese characters excluding compact tables/figures) that lets a busy supervisor verify the paper's claim, V&V hierarchy, figure/table plan, data readiness, and open decisions in 10–15 minutes before Phase 2 drafting (`paper/draft.md`).

Two modes are supported:
- **Default mode — Concise single-language overview** (Chinese-primary by default, or English-primary when working with an English-speaking advisor). Use this unless the user explicitly asks for a full bilingual storyboard.
- **Optional mode — Full bilingual paragraph storyboard** (one English paragraph followed by its Chinese translation). Use only when the user explicitly requests bilingual paragraphs or needs a draft-like bilingual DOCX via `scripts/storyboard_to_docx.py`.

---

## Mode A (Default): Concise Single-Language Overview (2–3 Page Blueprint)

### Page Budget & Section Weighting

| Section | Budget | Focus |
| :--- | :---: | :--- |
| Title, Central Thesis & Advisor Decisions | ~0.25–0.4 p. | Working title, target journal, 1-sentence thesis, upfront terminology/scope decisions |
| Overview & Introduction Skeleton | ~0.5 p. | 1-paragraph overview, 3–4 claim-mapped contributions, 4 progressive gap bullets with `[@citekey]` |
| Theory & Methodology | ~0.5–0.75 p. | Governing equations (named/anchored, not derived), algorithmic novelty vs. baseline, workflow schematic |
| Benchmarks & Results *(core)* | ~1.0–1.25 p. | Ordered by V&V hierarchy/importance (never chronologically); reproducibility capsule, status tags, compact tables, 1-line figure/table specs with takeaways |
| Discussion & Conclusions | ~0.25–0.4 p. | Synthesized takeaways (not copy-pasted from Results), limitations/edge cases, concrete next steps |

### Rules

1. **Single primary language with targeted bilingual terms.** Write the outline in one primary language (Chinese-primary by default). Retain bilingual pairs (`中文（English）`) **only** for:
   - the proposed manuscript title (both Chinese and English);
   - newly proposed methods, data structures, or workflows;
   - key domain concepts and standard acronyms on first mention.
   Verify key English and Chinese terms against ANE/PNE titles/abstracts and domestic nuclear-engineering journals before locking them (see `references/ane_pne_style_policy.md` §3.5).
2. **Upfront advisor-decision section.** Place a short `## 拟请导师重点确认事项` (or `## Decisions for Advisor`) block right below the title/thesis containing only items that require advisor sign-off: title/terminology table (proposed vs. alternatives) and major scope/experiment choices (e.g., whether to run an extra benchmark).
3. **Hide internal self-checks.** Do **not** clutter the advisor outline with routine author verification notes (e.g., minor log-accounting checks, bibliography metadata checks, or internal parameter cross-checks). Keep those tracked in `paper/gap_backlog.md` or `paper/context/`.
4. **Claim-to-evidence alignment without metric repetition.** Replace the full Abstract + Highlights + full Conclusions triad with:
   - **核心论点 / Central Thesis**: 1 crisp sentence stating the exact claim to be defended;
   - **研究概览 / Overview**: 1 concise paragraph (~150–200 Chinese characters or ~120 English words) covering bottleneck, method, and scope;
   - **主要贡献 / Contributions**: 3–4 plain declarative bullets (no bold slogan titles), each mapping directly to a Methods subsection and a Results figure/table;
   - **Compact result tables** in Results carrying the quantitative evidence once;
   - **结论与后续工作 / Conclusions**: 3 concise synthesized bullets (limitations + engineering guidance) without repeating every number from Results.
5. **Argument-driven bullets, never a bare Table of Contents.** Every section and subsection must use full phrases or complete sentences stating the argument or finding—never 1–2 word topical headings or empty placeholders like *"results will be discussed"*. Present Sec. 1 as 4 progressive logic bullets (background -> conventional bottleneck -> grouped limitations of prior work with inline `[@citekey]` -> this paper's scope); full 5-paragraph prose is drafted in Stage 2C.
6. **Figure-first specs, V&V ordering & data-readiness tags.**
   - Order Results by **V&V hierarchy and claim importance** (e.g., analytic/aligned verification -> sensitivity/perturbation -> 3D full-core/scaling), never chronologically.
   - Open Results with a compact **Reproducibility & Scope Capsule** (solver approximation such as LS/FS, nuclear data library/groups, reference type, CPU hardware/core count).
   - Tag every benchmark subsection with its current status: `[已完成]` / `[运行中]` / `[计划中]` (or `[Done]` / `[Running]` / `[Planned]`).
   - Embed only **3–4 core figures**; for every secondary figure or table, write a **1-line spec** giving its axes/columns and a **1-sentence takeaway** (e.g., `@fig:aux1` — axes + takeaway), never bare IDs.
7. **Compact reference outline.** Group planned references into 3–4 thematic lines (`## 拟引用文献脉络`) with inline `[@citekey]` keys rather than a 15–20 item annotated bibliography list.
8. **Zero AI slop.** Follow `references/ane_pne_style_policy.md` §3 strictly—sober, direct nuclear-engineering prose in both Chinese and English, with no policy/corporate buzzwords, slogan-style headers, or excessive intensifiers.
9. **Placeholder tags with expected outcomes.** Keep advisor-visible experimental or figure placeholders (`[EXP_TODO: E# | ...]`, `[FIG_TBD: F# | ...]`) synced with `paper/gap_backlog.md`. In the outline, state a **1-line expected outcome / falsification criterion** for each pending run or figure so the advisor can judge whether it justifies compute time before you run it.

### Copyable Skeleton (Default Single-Language Overview)

```markdown
---
target_journal: "Annals of Nuclear Energy (ANE)"
---

# 中文论文标题

> **拟定英文标题**：Final English Paper Title
> **核心论点**：用一句话写清本文要证明的核心方法与量化收益（与第 4 节指标一致）。

## 拟请导师重点确认事项

1. **核心新术语定稿**：

| 概念 | 拟用术语 | 备选术语 |
| :--- | :--- | :--- |
| 传统方法 | ...（English term） | ... |
| 本文方法 | ...（English term） | ... |

2. **关键实验取舍（E#）**：说明是否需要补充某项独立基准验证，以及不补/补充对结论边界的影响。

## 研究概览

一段约 150–200 字概述工程问题、本文方法、对比方案与验证算例。

**主要贡献与证据映射**：

* 第一条核心方法与机制（平实表述，不加口号式加粗小标题；对应 Sec. 2.2，@fig:workflow）。
* 第二条加速/数值机制与效果（对应 Sec. 3.2，@tbl:bench1）。
* 第三条验证结论与工程选用建议（对应 Sec. 4.3–4.4，@fig:main_res）。

## 1. 引言

* **问题背景**：用完整句子说明目标工程计算需求与精度/开销约束。
* **传统流程的开销**：指出常规做法的计算或建模瓶颈 [@key1]。
* **现有路线的局限**：按方法路线分组概括共同局限并附 `[@key2; @key3]`。
* **本文工作**：说明本文针对上述瓶颈的设计选择及第 2–4 节验证路径。

## 2. 核心方法

### 2.1 求解基础与传统开销
简述控制方程与常规流程开销。
*涉及公式*：`@eq:a`–`@eq:d`（仅标明方程含义与新增项，不展开推导）。

### 2.2 本文机制与流程
简述相对基线的新增算法/数据结构与假设边界。
*辅助图表规划*：
* `@fig:aux1` — 横纵轴/结构内容；一句话结论（拟证明的机理点）。

![核心流程图](../results/figures/fig_workflow.png){width=75%}

## 3. 关键误差修正 / 扩展方法

### 3.1 机理
...

### 3.2 对比方法与定性总结
（简述各方法核心思路 + 紧凑 3 行对比小表 + 1 张核心示意图）

## 4. 数值验证与性能分析

### 4.1 算例层次与复现配置
说明各算例的验证分工（由简到繁、按论点重要性排序），并给出复现要素：求解近似（如线性源 LS）、核数据库与能群数、独立参考解来源、CPU 平台与物理核数。

### 4.2 算例一：基础验证与精度分析（[已完成]）
* **验证目标**：隔离并验证核心算法无额外离散偏差。
* （1 张紧凑速览表 + 2–3 句物理与计算结论）

[EXP_TODO: E# | 算例规格；预期结果与判据：预期偏差 < X pcm，若超出则需调整 Y 方案]

### 4.3 算例二：三维/工程尺度对比与性能分析（[运行中] / [已完成]）
* **验证目标**：展示实际三维几何下的精度、核时与内存/并行收益。
* （1 张紧凑速览表 + 关键机理条目 + 1–2 张核心结果图）
* `@fig:aux2` — 横纵轴/对比基线；一句话结论。

### 4.4 工程选用建议与局限性
给出基于上述证据的适用范围、边界条件与已知局限。

## 5. 结论与后续工作

1. ...
2. ...
3. ...

## 拟引用文献脉络

* **基础方法与程序**：[@key1; @key2]
* **相关对照路线**：[@key3; @key4]
* **误差修正与基准**：[@key5; @key6]
```

---

## Mode B (Optional): Full Bilingual Paragraph Storyboard

Use this mode **only** when the user explicitly requests a bilingual paragraph-by-paragraph outline or a draft-shaped bilingual DOCX rendered by `scripts/storyboard_to_docx.py`.

### Rules

1. **Structure equals the draft.** The first H1 is the paper title, followed by Abstract, Keywords, Highlights, numbered sections, Elsevier back matter, and References last. A title containing plan, draft, outline, storyboard, 待定, 草稿, or 提纲 stops `storyboard_to_docx.py`.
2. **One paragraph is 1 to 3 English sentences**, followed on the next line by its idiomatic Chinese translation (no `[EN]`/`[ZH]`/`要点`/`P1` labels).
3. **One list level.** Flatten any nested list.
4. **Highlights are 3 to 5 English bullets**, each at most 85 characters including spaces, with no Chinese line underneath.
5. **Anchor lines.** On first appearance of `@eq:`, `@fig:`, or `@tbl:`, add one Chinese line describing the object.
6. **Citations.** Cite inline (`[@key]`) in both English and Chinese lines, and list each key once in References with a Chinese use line.
7. **Advisor notes.** Use HTML comments (`<!-- ... -->`) after the Chinese line; `storyboard_to_docx.py` renders them as gray italic `注：` lines.
8. **No `---` separator.** Headings separate sections.
9. **Introduction.** Runs five full paragraphs per `references/introduction.md` (900–1100 words, 12–18 citekeys).

## Placeholder Tags (Both Modes)

| Tag | Use |
| :--- | :--- |
| `[EXP_TODO: E# \| spec]` | Pending run, scaling study, or benchmark (in Mode A, include 1-line expected outcome / decision impact) |
| `[FIG_TBD: F# \| spec]` | Pending figure, with axes/content, anchor, and 1-sentence expected takeaway |
| `[TAB_TBD: T# \| spec]` | Pending table, with columns and takeaway |
| `[LIT_TODO: L# \| spec]` | Pending literature comparison |
| `[DATA_TBD: E# \| spec]` | Number still missing inside Abstract, Results, or Conclusions |
| `[CITE_NEEDED: topic]` | Background reference not yet in `04_refs.bib` |

Every ID also appears in `paper/gap_backlog.md`. Stage 03 runs `extract_gap_backlog.py` to sync it.
