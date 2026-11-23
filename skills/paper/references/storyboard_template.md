# Bilingual Paragraph-Level Storyboard Template (ANE / PNE)

Use this template for `paper/outline.md`. Each paragraph has paired `[EN]` / `[ZH]` topic sentences so the advisor can verify physical logic in 5 minutes while locking the English paragraph backbone.

---

## 1. Standardized Stub & Placeholder Syntax

Always use consistent IDs across `outline.md`, `draft.md`, and `gap_backlog.md` (`E1`, `E2`, `F1`, `T1`, `L1`...).

| Placeholder Tag | Purpose | Example |
| :--- | :--- | :--- |
| `[EXP_TODO: E# \| spec]` | Pending numerical simulation / scaling run | `[EXP_TODO: E1 \| 3D C5G7 unrodded 16–128 physical cores strong scaling + core·h]` |
| `[FIG_TBD: F# \| spec]` | Pending figure asset (link to `E#` if applicable) | `[FIG_TBD: F4 \| Dual-axis speedup & efficiency curve from E1, label @fig:c5g7_scaling]` |
| `[TAB_TBD: T# \| spec]` | Pending summary table | `[TAB_TBD: T2 \| Timing breakdown (ray-tracing/sweep/CMFD) & core-time, @tbl:timing]` |
| `[LIT_TODO: L# \| spec]` | Pending literature comparison baseline | `[LIT_TODO: L1 \| Compare outer iters & core-time vs. Author (2025) on 3D C5G7]` |
| `[DATA_TBD: E# \| spec]` | Downstream summary slot (Abstract/Conclusions) tied to `E#` | `[DATA_TBD: E1 \| Insert 3D C5G7 k_eff pcm bias, speedup, and 128-core efficiency]` |
| `[CITE_NEEDED: topic]` | Missing background reference not yet in `04_refs.bib` | `[CITE_NEEDED: Classical Tabuchi-Yamamoto polar quadrature paper]` |

---

## 2. Pandoc-Crossref Anchor Conventions

- **Citations:** `[@boyd2014_openmoc]` (parenthetical) or `@boyd2014_openmoc` (in-text).
- **Equations:** `$$ ... $$ {#eq:moc_char}` -> reference as `@eq:moc_char`.
- **Figures:** `![Caption](results/fig1.png){#fig:c5g7_err width=85%}` -> reference as `@fig:c5g7_err`.
- **Tables:** Place `Table: Caption {#tbl:c5g7_acc}` directly beneath/above Markdown table -> reference as `@tbl:c5g7_acc`.
- **Sections:** `## 2. Methodology {#sec:method}` -> reference as `@sec:method`.

---

## 3. Full Storyboard Skeleton (`paper/outline.md`)

```markdown
---
title: "[Working Title in English]"
target_journal: "Annals of Nuclear Energy (ANE)" # or Progress in Nuclear Energy (PNE)
status: "Outline v1 — Awaiting Human Gate Approval"
---

# Paper Storyboard Outline (中英对照段落级提纲)

> **Thesis Statement (核心论点):**
> - **[EN]:** ...
> - **[ZH]:** ...
>
> **Target Audience & Framing:** Direct 3D MOC (CORE-MOC) / OpenMC / MC–MOC Coupling / Pure CPU HPC.

---

## 0. Front Matter & Highlights (待定稿后由 Stage 2D 最终收口)
- **Abstract Plan:** Context (1–2 sentences) -> Gap (1 sentence) -> Method (2 sentences) -> Quantitative V&V & HPC results (`03_results.md` + `[DATA_TBD: ...]`) -> Impact (1 sentence). Target <= 250 words.
- **Highlights (3–5 bullets, each <= 85 chars incl. spaces):**
  1. `[EN]` ... (`XX chars`) / `[ZH]` ...
  2. `[EN]` ... (`XX chars`) / `[ZH]` ...
  3. `[EN]` ... (`XX chars`) / `[ZH]` ...

---

## 1. Introduction {#sec:intro}

- **P1 [EN]:** High-fidelity whole-core neutron transport simulation is essential for next-generation reactor design and safety analysis, yet full-3D pin-resolved calculations remain computationally demanding on CPU clusters.
- **P1 [ZH]:** 高保真全堆芯中子输运模拟对先进反应堆设计与安全分析至关重要，但三维栅元分辨计算在 CPU 集群上仍面临严峻的计算与内存开销。
  - **要点:** 引出工业级基准（C5G7 / BEAVRS / VERA / VVER）的规模挑战；引用 `[@key1; @key2]`。

- **P2 [EN]:** While the 2D/1D coupling framework has achieved widespread adoption, its axial transverse-leakage approximation introduces accuracy and stability challenges in strongly heterogeneous cores; conversely, Direct 3D MOC avoids these approximations at the cost of massive ray-tracing and memory overhead.
- **P2 [ZH]:** 尽管 2D/1D 耦合框架已广泛应用，其轴向横向泄漏近似在强非均匀堆芯中存在精度与稳定性隐患；相比之下，直接三维 MOC 消除了这类近似，却带来了巨大的射线追踪与内存负担。
  - **要点:** 结合 `05_lit_matrix.md` 对比现有确定论/蒙卡/耦合方案的定量瓶颈（核时、峰值内存、共振模块维护成本）；引用 `[@key3; @key4]`。
  - **占位:** `[LIT_TODO: L1 | 若需补充最新 Direct 3D MOC 或 MC–MOC 耦合综述对比]`

- **P3 [EN]:** To address this gap, this work presents [Core Method / Optimization in CORE-MOC or OpenMC–CORE-MOC], achieving [Key Capability] on pure CPU architectures without GPU acceleration.
- **P3 [ZH]:** 为弥补上述不足，本文提出了[核心方法/优化]，在纯 CPU 架构上实现了[核心能力]。
  - **要点:** 以 3 条精确 Contribution bullets 收束，每条与 Sec. 2/3 一一对应；末句简述全文结构。

---

## 2. Methodology {#sec:method}

### 2.1 Governing Equations and Direct 3D MOC / MC Formulation {#sec:method_physics}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点:** 引入 `@eq:moc_char`（及 CMFD / 燃耗 / 瞬态方程）；严格沿用 `02_equations.tex` 统一符号表。

### 2.2 Core Innovation (Algorithmic Coupling / Pure CPU HPC Architecture) {#sec:method_core}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点 (按课题方向选用):**
    - *CPU HPC 方向:* MPI 区域/角度分解、OpenMP 线程调度、SIMD 向量化维度、NUMA first-touch 与内存布局优化；绑定架构示意图 `@fig:arch_workflow`。
    - *MC–MOC 耦合方向:* OpenMC 微观/燃耗多群截面生成流程、输运截面修正（$P_0$/CMM/$P_N$）、均匀化等效（SPH/ADF）及统计噪声控制。
    - *六角形/聚变扩展:* VVER 六角形射线追踪与粗网映射，或固定源高阶各向异性散射处理。
  - **占位:** `[FIG_TBD: F1 | 方法流程图或 MPI+OpenMP+SIMD/NUMA 内存布局示意图]`

---

## 3. Numerical Results and Verification {#sec:results}

### 3.1 Verification Setup and Hardware Platform {#sec:res_setup}
- **P1 [EN]:** All numerical experiments are executed on [CPU model, sockets, NUMA nodes, physical cores, compiler flags] using [Nuclear data library] across [Benchmarks].
- **P1 [ZH]:** 所有数值实验均在[具体纯 CPU 硬件平台、核数类型及编译器配置]上完成，采用[核数据库]并覆盖[所选基准题]。
  - **要点:** 集中交代硬件与离散参数表 `@tbl:setup`（含射线间距、方位/极角、FSR/特征线/线段数，或 OpenMC 活跃/非活跃代与粒子数、收敛判据），避免后文重复。

### 3.2 Accuracy Verification (V&V Benchmarks) {#sec:res_vv}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点:** 汇报 $k_{\mathrm{eff}}$ (pcm)、棒功率 RMS/Max 误差（及 MC $1\sigma$ / FOM 注明 $T$ 定义）；绑定 `@tbl:vv_acc` 与 `@fig:pin_err`。
  - **占位:** `[EXP_TODO: E1 | ...]`

### 3.3 Pure CPU HPC Performance, Timing Breakdown & Scalability {#sec:res_hpc}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点:** 汇报耗时拆分（总时间、射线追踪、输运扫掠、CMFD）、`Total core-time (core·s / core·h)`、吞吐量（`tracks/s`, `segments/s`, `particles/s`）、强/弱扩展性与峰值内存；给出访存/NUMA/通信瓶颈机理分析；绑定 `@tbl:timing`、`@fig:scaling`。
  - **占位:** `[FIG_TBD: F2 | ...]`

### 3.4 Discussion and Limitations {#sec:discussion}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点:** 客观对比 `05_lit_matrix.md` 中的同类方法（注明算例前提差异）；坦诚说明当前边界条件、内存/噪声敏感度或适用范围。

---

## 4. Conclusions {#sec:conclusions}
- **P1 [EN]:** ...
- **P1 [ZH]:** ...
  - **要点:** 3–4 条编号定量结论（与 Abstract 与 Results 100% 一致）+ 1 段具体后续工作（如 VVER 全堆芯、瞬态或聚变 MC–MOC 耦合）。

---

## 5. Elsevier Mandatory Statements (Back Matter)
- CRediT authorship contribution statement
- Declaration of competing interest
- Data availability
- Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

---
