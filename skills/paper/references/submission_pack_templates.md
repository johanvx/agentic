# ANE / PNE Submission Pack Templates (`paper/submission/`)

Generate these four deliverables during **Pass 3 (`--pass 3`)**. Verify every fact against `paper/context/` and `paper/draft.md`.

---

## 1. `paper/submission/highlights.md` (Mandatory for ANE & PNE)

Rules:
- Exactly **3 to 5 bullet points**.
- Every single bullet MUST be **<= 85 characters including spaces** (count explicitly and verify).
- No abbreviations undefined in the bullet itself unless universally standard (e.g., `3D MOC`, `CMFD`, `CPU`, `MC`).

```markdown
# Highlights (Elsevier <= 85 Characters Including Spaces)

- Direct 3D MOC transport sweep is optimized on pure CPU nodes via SIMD and NUMA. *(81 chars)*
- Adaptive CMFD damping converges 3D C5G7 in 21 iterations without manual tuning. *(81 chars)*
- CORE-MOC achieves 81.4% strong-scaling efficiency across 16–128 physical cores. *(79 chars)*
- OpenMC-to-MOC multigroup coupling matches full-core reference within 20 pcm. *(78 chars)*
```

---

## 2. `paper/submission/cover_letter.md`

```markdown
# Cover Letter

Date: YYYY-MM-DD

Dear Editor-in-Chief,
[Annals of Nuclear Energy / Progress in Nuclear Energy]

Please find enclosed our manuscript entitled **"[Exact Final Title]"** by [Author List] for consideration for publication as a [Full-Length Research Article / Technical Note] in *[Annals of Nuclear Energy / Progress in Nuclear Energy]*.

### Motivation and Key Contributions
[1 short paragraph (3–4 sentences) stating the specific reactor physics or pure CPU HPC bottleneck addressed—e.g., Direct 3D MOC computational/memory wall, MC–MOC multigroup XS/depletion coupling avoiding complex deterministic resonance modules, or VVER/transient/fusion extension.]

Specifically, this work makes the following contributions:
1. [Concrete methodological/HPC contribution with verified metric]
2. [Concrete V&V benchmark accuracy result on C5G7 / BEAVRS / VERA / VVER]
3. [Concrete computational performance / core-time / scalability finding]

### Scope Fit and Declarations
- **Journal Fit:** This work aligns directly with the scope of *[ANE / PNE]* in advancing high-fidelity reactor physics methods and reproducible nuclear simulation software.
- **Originality & Exclusivity:** This manuscript is original, has not been published previously, and is not under consideration for publication elsewhere. All authors have read and approved the final version of the manuscript.
- **Competing Interests:** The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.
- **Generative AI Disclosure:** Consistent with Elsevier's publishing ethics policy, the limited use of AI-assisted tools for text structuring and language editing (strictly constrained to author-verified simulation data and equations) is transparently declared in the manuscript.

Thank you for your time and consideration. We look forward to the peer-review process.

Sincerely,

[Corresponding Author Name], [Title]
[Department / Institution]
[Email Address]
```

---

## 3. `paper/submission/elsevier_statements.md` (Sync Verbatim Into `paper/draft.md`)

```markdown
## CRediT authorship contribution statement
**[First Author]:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data curation, Writing – original draft, Visualization.
**[Supervisor / Corresponding Author]:** Conceptualization, Resources, Supervision, Project administration, Funding acquisition, Writing – review & editing.

## Declaration of competing interest
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Data availability
The benchmark specifications analyzed in this study (e.g., OECD/NEA C5G7, BEAVRS, VERA, VVER) are publicly available from the cited references. Simulation datasets, input configurations, and post-processing scripts generated during this study are available from the corresponding author upon reasonable request.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process
During the preparation of this work, the author(s) used [Tool Name, e.g., Antigravity / Pi] in order to assist with structured literature comparison, manuscript drafting, and language editing based strictly on author-verified simulation data, solver logs, and equations. After using this tool, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the published article.
```

---

## 4. `paper/submission/submission_checklist.md`

```markdown
# Final ANE / PNE Pre-Submission Checklist

- [ ] **Fresh-Session Zero-TBD Audit:** Ran the stage 04 audit in `submission` mode with **0 `P0` blockers** and **0 remaining `TODO`/`TBD` stubs**.
- [ ] **Ground-Truth Sign-Off:** Every number in Abstract, Tables, Captions, and Conclusions matches `paper/context/03_results.md` verbatim.
- [ ] **BibTeX & DOI Verification:** Ran `bib_lookup_verify.py verify paper/context/04_refs.bib` with 0 unresolved DOIs or mismatches.
- [ ] **Highlights Length Check:** All 3–5 bullets in `paper/submission/highlights.md` verified at **<= 85 characters including spaces**.
- [ ] **Reproducible Figures:** All data plots were generated programmatically from simulation outputs (no AI-generated/altered numerical plots; >= 300 dpi or vector PDF/SVG).
- [ ] **Elsevier 2026 Compliance:** CRediT, Competing Interest, Data Availability, and GenAI Declaration included in the manuscript; no sensitive/restricted reactor parameters uploaded to non-private free tools.
- [ ] **Submission Build & Line-Number Check:**
  - Compiled DOCX (stage 06 with or without `--line-numbers`) or exported `elsarticle` `.tex`.
  - **Editorial Manager Preview Check:** After uploading to Editorial Manager, inspect the auto-generated review PDF to confirm there are **no double line numbers** (if the portal auto-adds line numbers, re-compile DOCX without `--line-numbers`).
```
