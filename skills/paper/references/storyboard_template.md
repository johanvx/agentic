# Bilingual paragraph storyboard (ANE / PNE)

`paper/outline.md` is the draft's skeleton, not a planning document. It already
reads like the manuscript: one English paragraph, then the same paragraph in
Chinese. The advisor checks the physics in minutes, and stage 2D turns the same
structure into `paper/draft.md`.

Stage 06 renders the outline with `scripts/storyboard_to_docx.py`. Read this file
before writing the outline, so the Word file needs no repair afterwards.

## Rules

1. **Structure equals the draft.** The first H1 is the paper title. Then Abstract,
   Keywords, Highlights, numbered sections, the Elsevier back matter, and
   References last. Use the final title and the final section names. A title that
   still says plan, draft, outline, storyboard, 待定, 草稿, or 提纲 stops the build.
2. **One paragraph is 1 to 3 English sentences.** The next line is the Chinese
   translation of that paragraph. No `[EN]` or `[ZH]` marker, no `要点`, `占位`, or
   `P1` label, and no explanatory sentence about the paragraph. The Introduction is
   the exception: its own rule is rule 10.
3. **One list level.** Contributions and Highlights may be lists. A body paragraph
   is never a list item. Flatten any indented list.
4. **Highlights are 3 to 5 English bullets**, each at most 85 characters including
   spaces. No Chinese line under a Highlight.
5. **A placeholder is either a whole line or part of a sentence.** When the whole
   paragraph is missing, put the tag on its own line. When only one number is
   missing, keep the tag inside the sentence.
6. **Every anchor gets one explanation line.** The first time `@eq:`, `@fig:`, or
   `@tbl:` appears, add a line below the Chinese line. The line starts with the
   anchor, then one Chinese sentence that says what the object contains.
7. **A citation sits in the sentence and again in References.** Write
   `[@boyd2014_openmoc]` or `[@key1; @key2]` in the English sentence and in its
   Chinese line, so the advisor reads the claim and its support together. Then list
   each key once in References, on its own line, with a Chinese line below it that
   gives its use. No other inline note.
8. **A decision for the author is an HTML comment**, written after the Chinese
   line. The DOCX renders it as a gray italic `注：` line.
9. **No `---` separator.** Headings separate sections.
10. **The Introduction runs five full paragraphs.** Follow
    `references/introduction.md`: the five reader questions with their word
    budgets, 12 to 18 citekeys, and inline citations. A topic-sentence list does not
    satisfy this section. The outline version is provisional, because stage 2C
    rewrites it against the final results; keep `[DATA_TBD]` and `[CITE_NEEDED]`
    inside the sentence while the evidence is missing.

## Placeholder tags

| Tag | Use |
| :--- | :--- |
| `[EXP_TODO: E# \| spec]` | Pending run, scaling study, or benchmark |
| `[FIG_TBD: F# \| spec]` | Pending figure, with the anchor it will carry |
| `[TAB_TBD: T# \| spec]` | Pending table |
| `[LIT_TODO: L# \| spec]` | Pending literature comparison |
| `[DATA_TBD: E# \| spec]` | Number still missing inside Abstract, Results, or Conclusions |
| `[CITE_NEEDED: topic]` | Background reference not yet in `04_refs.bib` |

Every ID also appears in `paper/gap_backlog.md`. Stage 03 runs
`extract_gap_backlog.py` to sync it.

For Sec. 1, follow `references/introduction.md` and rule 10. The short example
below illustrates formatting, not the required depth of argument. Its numbers are
illustrative, not manuscript evidence.

## Copyable skeleton

```markdown
# Direct 3D MOC of Control-Rod Movement in a Full-Core C5G7 Benchmark

# Abstract

A whole-core method of characteristics solver now resolves control-rod movement
without an axial leakage model. On 128 physical cores the solver holds 81.4%
parallel efficiency while the pin power root-mean-square error stays at 3.1%.
The result shows that Direct 3D MOC is affordable for a moving-rod transient on a
pure CPU cluster.

全堆芯特征线求解器无需轴向泄漏模型即可分辨控制棒移动。在 128 个物理核上，
求解器保持 81.4% 的并行效率，棒功率均方根误差为 3.1%。结果表明，纯 CPU
集群上的 Direct 3D MOC 足以承担移动棒瞬态计算。

# Keywords

Direct 3D MOC; control-rod movement; C5G7; method of characteristics; CPU parallelism

Direct 3D MOC；控制棒移动；C5G7；特征线法；CPU 并行

# Highlights

- Direct 3D MOC removes the axial leakage approximation of 2D/1D coupling.
- Ray-tracing throughput rises 2.4× after AVX-512 energy-group vectorization.
- 128-core strong scaling reaches 81.4% efficiency at 3.1% pin power RMS.
- Peak memory falls 27% after NUMA first-touch and layout reordering.

# 1. Introduction

Whole-core transport must resolve every pin, so a three-dimensional calculation
remains the expensive option for transient analysis. The 2D/1D framework reduces
the cost, but its axial leakage approximation limits accuracy in a core with
strongly heterogeneous control rods.

全堆芯输运必须分辨每根燃料棒，因此三维计算在瞬态分析中仍是昂贵选项。2D/1D
框架降低了成本，但其轴向泄漏近似在控制棒强非均匀的堆芯中限制了精度。

<!-- 确认是否保留 2D/1D 对比：审稿人可能要求定量说明轴向泄漏误差。 -->

This work couples a Direct 3D MOC solver with a rod-movement model and measures
both accuracy and throughput on the C5G7 benchmark [@boyd2014_openmoc].

本文把 Direct 3D MOC 求解器与控制棒移动模型耦合，在 C5G7 基准题上同时测量精度与吞吐量 [@boyd2014_openmoc]。

# 2. Methodology

The transport equation is discretized along each track, and the scalar flux
follows from the angular flux by quadrature.

输运方程沿每条特征线离散，标量通量由角通量经求积得到。

@eq:moc-transport
该式给出沿特征线的角通量递推，以及标量通量求积。

[FIG_TBD: F1 | MPI, OpenMP, and SIMD data layout of the transport sweep]

# 3. Results

Strong scaling is measured from 16 to 128 physical cores at fixed ray spacing.

在固定射线间距下，从 16 个到 128 个物理核测强扩展。

[DATA_TBD: E1 | Insert 128-core efficiency, k_eff bias in pcm, and pin power RMS]

# 4. Conclusions

Direct 3D MOC resolves control-rod movement on a pure CPU cluster with 81.4%
parallel efficiency at 128 physical cores.

Direct 3D MOC 在纯 CPU 集群上分辨控制棒移动，128 个物理核时并行效率为 81.4%。

# CRediT authorship contribution statement

First author: conceptualization, methodology, software, writing – original draft.

第一作者：概念化、方法、软件、初稿撰写。

# Declaration of competing interest

The authors declare no competing interest.

作者声明无利益冲突。

# Data availability

Simulation logs are available from the corresponding author on request.

仿真日志可向通讯作者索取。

# Declaration of generative AI and AI-assisted technologies

Pi assisted with language editing of author-verified content.

Pi 协助了经作者核验内容的语言编辑。

# References

[@boyd2014_openmoc]
OpenMOC 的实现，作为 CORE-MOC 的算法来源。

[@romano2015_openmc]
OpenMC 的连续能量蒙卡实现，用于截面生成与对比。
```

## Legacy outlines

An older storyboard with `[EN]` / `[ZH]` markers, `要点` / `占位` labels, `P1`
labels, or `>` blockquotes still converts, and none of those labels reaches the
DOCX. Write new outlines in the shape above, because the conversion keeps the
older wording and cannot recover a missing anchor line.
