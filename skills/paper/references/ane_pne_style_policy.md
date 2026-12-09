# ANE / PNE Engineering Style, Anti-AI-Slop & Elsevier Compliance Policy

**Global rule across stages 01–05:** Apply §1–§3 to all prose written in any stage (literature matrix notes, `01_facts.md` claims, `scope.md`, `outline.md`, `draft.md`, and all revision passes) to prevent upstream style drift. Run heavy gate checks (§4–§5) at stage 03 handoff, stage 04 audit, and stage 05 `--pass 3`.

---

## 1. Journal Tone & Framing (ANE vs. PNE)

- **Annals of Nuclear Energy (ANE):** Favors concise, rigorous mathematical formulations, solver algorithms, V&V benchmark precision, and reproducible computational performance analyses. Avoid broad textbook introductions; get to the transport/HPC bottleneck within Paragraph 1–2.
- **Progress in Nuclear Energy (PNE):** Welcomes both methodological papers and broader engineering/system/review studies; allows slightly richer contextual motivation while maintaining strict quantitative discipline.
- **Voice:** Calm, objective, and engineering-oriented. State numerical observations first, then explain the underlying neutronics or computer-architecture mechanism (e.g., *why* NUMA cross-socket latency or CMFD optical thickness drives the trend).

---

## 2. Reactor Physics & CPU HPC Precision Rules

1. **Direct 3D MOC vs. 2D/1D:** Always write **Direct 3D MOC** (or *True/Full 3D MOC*) when describing CORE-MOC's 3D ray-tracing formulation; reserve **2D/1D** strictly for radial-MOC / axial-1D coupled schemes.
2. **Error Units:** Report reactivity/$k_{\mathrm{eff}}$ differences in **pcm** ($1\;\mathrm{pcm} = 10^{-5}\;\Delta k$ or $10^{-5}\;\Delta\rho$, state definition if reactivity is used) and power distribution errors in **%** (both **RMS** and **maximum** pin/assembly relative error).
3. **Monte Carlo Uncertainty & FOM:** Always pair MC estimates with $\pm 1\sigma$ (or relative standard error $R$). Whenever reporting **FOM** ($= 1/(R^2 T)$), explicitly define whether $T$ is **wall-clock time** or **total core-time**, and confirm source convergence (e.g., Shannon entropy).
4. **Core-Time & Hardware Transparency:** When reporting **Total core-time** (`core·s` or `core·h`), state the exact core count (`MPI ranks × OpenMP threads`) and whether cores are **physical cores** or **SMT logical threads**.
5. **Cross-Paper Fairness:** Never compare wall-clock times or speedups against prior literature without explicitly noting differences in discretization (ray spacing, angles, energy groups, convergence tolerance) and hardware generation.
6. **Symbol Discipline:** Define every symbol upon first appearance in prose and keep notation 100% consistent with `paper/context/02_equations.tex`.
7. **No False Precision:** Report a number at the precision the comparison supports. A difference of one or two significant digits is written with those digits, for example `0.3 pcm`, not `0.312 pcm`. The log may carry more digits than the claim can defend.
8. **Percent versus Percentage Point:** A change from 91% to 85% is six **percentage points**, not six percent. A relative change is a percentage. State which one the sentence reports. These reporting rules follow Heiser's benchmarking guidance.

---

## 3. Anti-AI-Slop Policy, Chinese Domain Hygiene & Terminology Verification

Eliminate **lexical clichés**, **structural AI-isms**, **Chinese AI/corporate buzzwords**, and **unattested terminology coinages** across both English and Chinese prose.

### 3.1 English Lexical Clichés (Inflated Vocabulary)

| Banned / Flagged Clichés | Preferred ANE/PNE Engineering Replacement |
| :--- | :--- |
| *delve into, dive deep into* | *examine, analyze, evaluate, investigate* |
| *tapestry, landscape, realm, paradigm shift* | *framework, domain, methodology, formulation* |
| *groundbreaking, revolutionary, game-changing, unprecedented* | State the exact gain: *reduces wall-clock time by 1.91×*, *eliminates manual damping tuning* |
| *underscore, highlight the importance of, play a pivotal/crucial role* | *demonstrate, indicate, show, govern, dominate* |
| *leverage, harness, utilize* (when simple verb fits) | *use, employ, apply, exploit (for SIMD/NUMA locality)* |
| *foster, bolster, spearhead, testament to, seamless(ly)* | *improve, increase, support, consistent with, direct(ly)* |
| *in summary / in conclusion, this study paves the way for...* | State concrete engineering next steps directly |
| Throat-clearing openers (*"It is worth noting that...", "Notably, ..."*) | Cut the opener and start with the physical subject |

### 3.2 Structural AI-isms (Rhetorical & Syntactic Patterns)

Flag and rewrite any of the following discourse-level AI patterns across outlines, drafts, and revisions:

| Structural AI-ism | How to Spot It | Preferred ANE/PNE Rewrite Strategy |
| :--- | :--- | :--- |
| **Antithetical aphorisms (*"not X, but Y"* / *"X, not Y"*)** | Punchy rhetorical contrasts used repeatedly for dramatic emphasis (e.g., *"must be affordable, not merely possible"*, *"The cost is not A; it is B"*, *"cheaper is not more accurate"*). | Replace dramatic contrast with plain causal prose stating the exact physical or computational trade-off. |
| **Slogan wrap-ups & forced symmetry** | Advertising-style closing sentences (*"Together they turn a per-position model into a per-sequence model"*) or rigid rhetorical triads (*"Three decisions follow"*, *"Each cluster solves one half: the first..., the second..., the third..."*). | Transition plainly from the identified technical gap to the proposed formulation without slogans or forced parallelism. |
| **Business jargon & colloquial metaphors** | Management or informal metaphors replacing standard technical terms (e.g., *design deliverable*, *bookkeeping risk*, *pays the overhead N times*, *collapses the pieces*, *machinery*, *to all printed digits*). | Use domain-standard engineering vocabulary (*key core design parameter*, *error-prone manual input preparation*, *incurs the overhead N times*, *homogenises the material segments*, *mechanism*, *to five decimal places ($10^{-5}$)*). |
| **Telegraphic verb chains & clipped prose** | Over-compressed clauses created to chase short sentence metrics (e.g., *"sets X, updates Y, solves and stores"*). | Write complete, natural technical clauses that preserve logical connectors and exact mathematical subjects. |
| **Unexplained tautologies** | Closing a quantitative paragraph with a vacuous truism (*"so accuracy trades off with cost"*). | Replace with a specific quantitative trade-off (e.g., *"reducing peak error by 6× at 2.1 percentage points of extra core-time"*). |

### 3.3 Anti-Translationese (When Bilingual Mode Is Used)

Never produce word-for-word English-to-Chinese calques. Rewrite Chinese sentences into idiomatic domestic nuclear-engineering prose:
- Avoid literal calques of English metaphors (e.g., “设计交付物”, “记账风险”, “特征值打印位一致”, “代价要付 N 次”, “跟随解而不是滞后一个迭代”).
- Use standard Chinese reactor-physics terminology (e.g., “堆芯设计核心参数”, “人工建模繁琐易错”, “与基准解在小数点后五位完全一致”, “重复产生 N 次扫描开销”, “每步外迭代后即按最新通量更新截面”).

### 3.4 Chinese Nuclear-Engineering Anti-AI-Slop (Outlines, Notes & Reports)

Even when writing directly in Chinese without English translation, strip LLM policy/corporate jargon, slogan headers, and inflated modifiers:

| Flagged Chinese AI-ism | Preferred Reactor-Physics Chinese Replacement |
| :--- | :--- |
| 治理 / 治理策略（如“尖齿效应治理”） | 修正 / 修正方法 / 处理方法（如“尖齿效应修正”“尖齿效应处理方法”） |
| 痛点 / 抓手 / 赋能 / 闭环 / 协同（如“多棒组协同移动”） | 开销 / 局限 / 瓶颈 / 支持 / 同时移动 |
| 洞察 / 关键洞察 / 底层逻辑 | 主要结果分析 / 物理原因 / 机理 |
| 精度—核时权衡 / 核心权衡（高频重复） | 精度与计算开销 / 精度与核时特点 |
| 保真度（泛用） / 解耦验证设计 / 两档选型准则 | 曲线精度 / 曲线形态 / 双算例验证设计 / 工程选型建议 |
| 口号式“零XX”（零失配、零附加误差、零网格增长） | 无材料—网格失配 / 未引入额外误差 / 不增加网格规模 |
| 口号式加粗短句小标题（`**一次扫描、运行时更新**：...`） | 平实的完整工程陈述句 |
| 堆砌程度副词（大幅、剧烈、高度贴合、激增、刻意激发、免除） | 用具体数值和中性动词替代（减少、放大、接近、增加、用于测试、避免） |

### 3.5 Journal-Corpus Terminology Verification (ANE / PNE)

Before locking any key technical phrase, section title, or newly proposed term in `scope.md`, `outline.md`, or `draft.md`:
1. **Search ANE and PNE titles/abstracts** (plus existing `paper/context/04_refs.bib` entries) to confirm how the reactor-physics community actually names the concept.
2. **Verify Chinese equivalents** against domestic nuclear-engineering journals (*Nuclear Power Engineering* 《核动力工程》, *Atomic Energy Science and Technology* 《原子能科学技术》) when writing Chinese outlines.
3. **Reject unattested LLM coinages** (e.g., `cusping mitigation` / “尖齿治理”) in favor of verified journal usage (e.g., `cusping correction` / `cusping treatment` / `decusping`; “尖齿效应修正” / “尖齿效应处理方法”).

**Concrete Rewrite Example:**
- **Bad (Lexical + Structural AI Slop):** *"Notably, our groundbreaking framework seamlessly leverages SIMD vectorization to revolutionize 3D MOC—making full-core sweeps affordable, not merely possible, and turning a memory-bound kernel into a compute-bound one."*
- **Good (ANE/PNE):** *"Vectorizing the inner energy-group loop over AVX-512 lanes increases segment-integration throughput by 2.4× on a single socket, confirming that the 3D MOC transport sweep is memory-bandwidth bound prior to data-layout reordering."*

---

## 4. Elsevier Mandatory Submission Components (2026 Policy)

Include these blocks at the end of `paper/draft.md` (populated or clearly marked for final author sign-off):

### Highlights Rules
- 3 to 5 bullet points.
- Maximum **85 characters per bullet (including spaces)**.
- Focus on concrete technical findings, not generic topic descriptions.

### CRediT Authorship Contribution Statement

```markdown
## CRediT authorship contribution statement
**First Author:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Writing – original draft.
**Supervisor / Co-author:** Conceptualization, Resources, Supervision, Project administration, Funding acquisition, Writing – review & editing.
```

### Data Availability Statement

```markdown
## Data availability
The benchmark specifications used in this study are publicly available from the cited OECD/NEA and benchmark repositories. Simulation datasets and post-processing scripts generated during this study are available from the corresponding author upon reasonable request.
```

### Declaration of Generative AI and AI-Assisted Technologies (Elsevier 2026)

_(Mandatory whenever AI assisted beyond basic spelling/grammar checking; adapt tool name accurately before submission.)_

```markdown
## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process
During the preparation of this work, the author(s) used [Tool Name, e.g., Antigravity / Pi] in order to assist with literature matrix structuring, manuscript drafting, and language editing based strictly on author-verified simulation data and equations. After using this tool, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the published article.
```

_(Reminder: Never use generative AI to synthesize, alter, or enhance numerical result figures or graphical abstracts; all data plots must be generated reproducibly from simulation outputs.)_

---

## 5. Measure the prose, do not eyeball it

Run this block on the English text you just wrote, before you claim a polish pass. It reads Markdown, drops code, math, figures, tables, and headings, then prints four numbers. Run it on `paper/draft.md`, never on a Chinese or bilingual `paper/outline.md`.

```bash
md=paper/draft.md   # the file or section to measure
python3 - "$md" <<'PY'
import re, statistics as st, sys
from pathlib import Path

text = "\n".join(Path(p).read_text(encoding="utf-8") for p in sys.argv[1:])
text = re.sub(r"```.*?```", " ", text, flags=re.S)
text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
text = re.sub(r"\$[^$]*\$", " ", text)
text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
text = re.sub(r"^\s*\|.*$", " ", text, flags=re.M)
text = re.sub(r"^\s*#+.*$", " ", text, flags=re.M)

sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) > 2]
if not sentences:
    sys.exit("no prose found")
lengths = [len(s.split()) for s in sentences]
words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
starters = {"the", "this", "these", "a", "an", "it", "we", "our"}
subject_first = sum(
    1 for s in sentences if re.split(r"[\s,;:]", s.strip())[0].lower() in starters
)
long_sentences = sum(1 for n in lengths if n > 35)
print(f"{len(sentences)} sentences | mean {st.mean(lengths):.1f} words | "
      f"letters/word {st.mean(len(w) for w in words):.2f}")
print(f"over 35 words {long_sentences} ({long_sentences / len(sentences):.0%}) | "
      f"subject-first {subject_first / len(sentences):.0%}")
PY
```

A file that holds only equations or code stops with `no prose found` and exit code 1. That message means empty input, not a failed check.

| Metric | Target | Why |
| :--- | :--- | :--- |
| Mean sentence length | under 20 words | Alley, Hobrom, and Sijwali measured AI summaries at 22.2 words per sentence against 19.9 in the reports they summarized |
| Sentences over 35 words | none | One long sentence hides a second claim |
| Letters per word | watch the trend between drafts | The same study measured 6.1 characters per word for AI text and 4.9 for the reports. This script counts letters, so do not compare its number with those two: reactor-physics terms raise it, and the right comparison is between drafts |
| Subject-first openers | about half or fewer | In the same study, 85% of the AI sentences began with the subject, which leaves fewer chances to connect sentences |

The opener count is a rough keyword test. Read the flagged sentences before you rewrite them. Report the four numbers when the user asks for a polish pass, and compare them with the previous draft. A number that moves the wrong way is a reason to look, not a reason to rewrite a correct sentence. **Never sacrifice natural engineering syntax, drop necessary technical qualifiers, or introduce telegraphic / aphoristic *"not X, but Y"* punchlines merely to force mean sentence length below 20 words.**

The study behind these figures rewrote reports from one engineering course and compared the summaries with the originals. It supports the direction of each target, not a hard cutoff for a reactor physics manuscript: M. Alley, H. Hobrom, and S. Sijwali, "Three Stylistic Weaknesses of AI Writing in Engineering Documents and Prompts to Address Those Weaknesses," extended abstract, 2026 ASEE St. Lawrence Regional Conference, Ithaca, NY, 25 April 2026, summarized at <https://www.craftscicom.org/chatgpt_style_summaries.html>.
