# Worked examples

These examples follow one hypothetical project: locality-aware scheduling for tail
latency in disaggregated storage. The numbers are illustrative, not results from a
real study. Use the pattern, not the values.

The examples assume the `scientific-writing` skill and the templates in
`assets/research-project/`. Use Example 1 to start, Example 2 to synthesize,
Example 3 to review, Example 4 to plan, Example 5 to check bilingual
consistency, and Example 6 to port a Typst draft to a submission format.

The paths use LaTeX names such as `draft.tex` and `report.tex`. The same workflow
works with Word files such as `draft.docx`. For Word, return Word comments and use
the page or paragraph as the locator.

## 1. Start the project record

Existing materials: a simulator, production traces, a draft introduction, and
three related papers.

### `RESEARCH.md` excerpt

```markdown
## Question

Does network-locality-aware task placement reduce p99 request latency in a
disaggregated storage cluster without reducing throughput?

## Hypotheses

- H1: Locality-aware placement reduces cross-rack traffic and lowers p99 latency
  at the same throughput.
- H2: The gain comes from locality, not from a change in batch size or
  replication factor.

## Scope

- In scope: 8 to 64 nodes, three traces, simulation and a 10-run cluster test.
- Out of scope: wide-area networks, heterogeneous hardware, write-heavy workloads.
- Target venue: a systems conference.
- Language: English.

## Success criteria

- C01: The baseline reproduces the published p99 within 10 percent.
- C02: p99 falls by at least 15 percent at equal throughput, with a 95 percent
  confidence interval that excludes zero.
- C03: An ablation shows that the gain comes from locality, not from a changed
  batch size.

## Non-negotiables

- Do not tune the placement threshold to match the target.
- Do not drop the three runs that hit GC pauses.
- Do not change the p99 definition, batch size, or replication factor.
- Report the ablation even if it is weak or negative.
```

### `TASKS.md` task card

```markdown
## Task T03

- **Question:** Does locality-aware placement reduce p99 at equal throughput?
- **Depends on:** T02, baseline reproduction.
- **Allowed paths:** `src/scheduler/`, `analysis/plot_tail.py`.
- **Fixed items:** batch size, replication factor, trace, p99 definition.
- **One variable:** the placement policy.
- **Run budget:** one small trace, then 10 cluster runs.
- **Acceptance check:** C02.
- **Output path:** `runs/R07/`.
- **Stop condition:** baseline regression above 2 percent, or throughput loss
  above 2 percent.
- **Status:** proposed.
```

### `CHECKS.md` check

```markdown
### C02

- **What it tests:** p99 latency at equal throughput.
- **Reference:** baseline run R05 and the pre-registered trace analysis.
- **Procedure:** `uv run python analysis/tail.py runs/R05 runs/R07`.
- **Metric:** p99 request latency in milliseconds.
- **Threshold:** at least 15 percent lower than R05.
- **Rationale:** the trace analysis predicts an 18 to 25 percent reduction if
  cross-rack traffic is the main cause.
- **Pass condition:** the 95 percent confidence interval excludes zero and
  throughput is within 2 percent of R05.
- **Failure action:** stop, report the result, and do not tune the threshold.
```

### Prompt

> Read `RESEARCH.md`, `TASKS.md`, `CHECKS.md`, and `src/scheduler/`. Do not change
> the batch size, replication factor, trace, or p99 definition. Implement only the
> locality-aware placement policy in `src/scheduler/`. Run the small trace first,
> then the 10-run experiment. Record the command, commit, seed, input hash, and
> logs in `runs/R07/`. If p99 improves but throughput drops more than 2 percent,
> stop and report. Update `STATE.md`, `evidence/claims.csv`, and `TASKS.md`.

### What to check

- The agent did not change a fixed item.
- The baseline R05 reproduces the published value before T03 starts.
- The p99 definition and the confidence interval are written in the draft.
- The three GC runs are still in the analysis, or the sensitivity analysis is
  reported.

## 2. Synthesize results into a paper outline

### Source matrix

| Source | Question | Method | Finding | Limitation | Relation to this work |
|---|---|---|---|---|---|
| Prior study A | Does locality matter? | Simulation | Cross-rack traffic raises tail latency | One workload | We test three workloads and a cluster. |
| Prior study B | Does placement help? | Heuristic | Gains at median latency | No tail analysis | We target p99 and report the tail. |
| Prior study C | What causes tail latency? | Trace analysis | Queuing and network both matter | No scheduler | We isolate the network component with an ablation. |

Replace the placeholders with verified references before drafting.

### Result matrix

| Run | Condition | Metric | Baseline | Delta | Uncertainty | Figure | Claim |
|---|---|---|---|---|---|---|---|
| R05 | Baseline | p99 48 ms | — | — | 95% CI [46, 51] | Fig. 2 | C01 |
| R07 | Locality-aware | p99 39 ms | 48 ms | -18.8% | 95% CI [36, 42] | Fig. 2 | C02 |
| R08 | Ablation: batch size only | p99 46 ms | 48 ms | -4.2% | 95% CI [45, 49] | Fig. 3 | C03 weak |

### One-page research brief

- **Question:** Does locality-aware placement reduce p99 without reducing
  throughput?
- **Gap:** prior work shows a median-latency gain, but not whether the tail moves.
- **Approach:** a locality-aware policy, a baseline reproduction, and an ablation.
- **Results:** p99 falls from 48 ms to 39 ms at equal throughput. The batch-size
  ablation alone lowers p99 by 4.2 percent, but the interval includes the
  baseline. The main gain is consistent with the locality mechanism. The ablation
  does not prove it.
- **Scope:** 8 to 64 nodes, three traces, read-heavy workloads.
- **Limitations:** the cluster test uses one hardware configuration. The ablation
  is weak and does not prove that locality is the only cause.
- **Next test:** a cache-aware placement A/B to see whether the gain survives when
  the cache hit rate is already high.

### Outline

1. Introduction: tail latency in disaggregated storage, the gap, the contribution.
2. Related work: placement, tail latency, and the two prior studies.
3. Design: the locality-aware policy and its assumptions.
4. Evaluation:
   - 4.1 Baseline reproduction.
   - 4.2 p99 at equal throughput.
   - 4.3 Ablation: batch size only.
   - 4.4 Sensitivity to cluster size.
5. Discussion: why the ablation is weak, and what it does not prove.
6. Conclusion: the result and the next test.

### Prompt

> Using only `evidence/claims.csv` rows with status `supported`, write a one-page
> research brief. Cover the question, gap, approach, three to five results with
> numbers and uncertainty, scope, limitations, and the next decisive test. Do not
> add a claim that is not in the ledger. Keep the weak ablation as a limitation,
> not as a positive result.

### What to check

- The 18.8 percent and the confidence interval match the result matrix.
- The abstract, results, and conclusion all say "at equal throughput."
- The weak ablation is reported as weak, not as confirmation.
- The prior-work placeholders are replaced with verified references.

## 3. Review an AI-assisted draft

### Draft excerpt

The example uses a LaTeX draft. For a `.docx`, the same findings become Word
comments anchored to the sentence, with a page or paragraph reference.

> Locality-aware placement reduced p99 latency by 35 percent (Fig. 2). This
> confirms that network locality is the dominant cause of tail latency
> [Example et al., 2025]. We removed the three runs with GC pauses because they
> were outliers.

The citation is intentionally unverifiable for this exercise. The numbers are
illustrative.

### Review output

**Blocking**

1. **Wrong number, line 1.** The draft says 35 percent. `claims.csv` C02 and Fig. 2
   report 18.8 percent (48 ms to 39 ms). Use the recorded value and add the 95
   percent confidence interval.
2. **Unverifiable citation, line 2.** `Example et al., 2025` cannot be opened or
   matched to a source. Remove it or replace it with a verified reference that
   supports the claim.
3. **Removed runs, lines 3-4.** The three GC runs were not excluded in
   `RESEARCH.md` or `CHECKS.md`. Restore them or report a pre-specified sensitivity
   analysis. Do not present the removal as a cleaning step.

**Major**

4. **Overclaim, line 2.** "Dominant cause" is stronger than the experiment. The
   result supports "locality-aware placement reduced p99 under these conditions."
   The ablation is weak, so the mechanism is not isolated.
5. **Missing uncertainty, line 1.** Add the 95 percent confidence interval and the
   number of runs.

**Minor**

6. **Style, line 1.** "reduced p99 latency by 18.8 percent" is clearer than a
   standalone percentage. Keep the units.

### Prompt

> Review this draft as a hostile but fair referee. Report blocking, major, and minor
> findings in that order. Check every number, citation, figure, and claim against
> `evidence/claims.csv` and `CHECKS.md`. Look for parameter tuning, dropped
> uncertainty, removed runs, zombie sections, inconsistent notation, and claims
> that exceed the scope. Do not rewrite the draft silently. Give the line, page, or
> comment anchor and the fix.

### Word variant

For `draft.docx`, open a copy and anchor a Word comment to each sentence. Put the
same finding and fix in the comment. Keep the text otherwise unchanged. Give the
page and paragraph in the reply. Do not convert the file to LaTeX.

### What to check

- Every blocking finding has a source or a ledger row.
- The review does not silently change the text.
- The author decides whether to restore the runs or report the sensitivity.

## 4. Plan the next step and review an idea

### Next-step table

| Question | Evidence needed | Cheapest decisive test | Cost | Risk | Decision |
|---|---|---|---|---|---|
| Does cache-aware placement add to locality-aware placement? | p99 at equal throughput with and without cache awareness | Simulator A/B on three traces | One day | The gain may vanish at high cache hit rates | Run the simulator test now |
| Does the gain hold at 64 nodes? | p99 and throughput at 64 nodes | Scale the cluster test | One week, 64 nodes | Resource contention | Wait for the simulator result |
| Does the gain hold for write-heavy workloads? | p99 for a write trace | One trace, 10 runs | Two days | The design may not apply | Park until the read result is stable |

### Idea review

- **Claim:** Combining cache-aware and locality-aware placement reduces p99 by
  another 10 percent.
- **Mechanism:** fewer remote cache misses and fewer cross-rack transfers.
- **Novelty:** prior work studies locality or cache placement, not both under tail
  latency.
- **Prior art:** three placeholders to verify before the test.
- **Evidence:** none yet. The current result covers locality only.
- **Falsification:** no p99 gain when the cache hit rate is already above 90
  percent.
- **Feasibility:** the simulator supports cache state. The cluster test needs one
  week.
- **Interest:** an application to disaggregated storage and the open problem of
  tail latency.
- **Risk:** the two mechanisms may overlap, so the combined gain may be small.
- **Verdict:** run the simulator A/B first. Park the cluster test until the
  simulator result is stable.

### Red-team prompt

> Argue against this idea. Give the strongest prior work that already covers it.
> State the most likely failure mode and the experiment that would falsify it.
> Then give the smallest result that would still be interesting if the main
> hypothesis fails.

### What to check

- The next step has a decisive test and a stop condition.
- The idea review separates the claim, the mechanism, and the evidence.
- The verdict is a decision, not a list of options.

## 5. Check an English and Chinese abstract pair

### English

> Locality-aware placement reduced p99 latency from 48 ms to 39 ms at equal
> throughput (10 runs, 95% CI [36, 42]).

### Chinese

> 局部性感知调度（locality-aware placement）在吞吐量不变的前提下，把 p99 延迟从
> 48 ms 降到 39 ms（10 次运行，95% 置信区间 [36, 42] ms）。

### Term table

| English | Chinese | First use | Later use |
|---|---|---|---|
| locality-aware placement | 局部性感知调度 | 局部性感知调度（locality-aware placement） | 局部性感知调度 |
| p99 latency | p99 延迟 | p99 延迟 | p99 延迟 |
| throughput | 吞吐量 | 吞吐量 | 吞吐量 |

### Prompt

> Compare the English and Chinese abstracts with `evidence/claims.csv` C02. Report
> any mismatch in number, unit, confidence interval, scope, or term. Check that the
> Chinese abstract uses full-width punctuation and defines the English term on
> first use. Do not change the numbers.

### What to check

- 48 ms, 39 ms, 10 runs, and [36, 42] appear in both.
- Both say "at equal throughput."
- The Chinese text does not say "显著" unless a test supports it.
- The term is defined once and then used consistently.

## 6. Draft in Typst, submit in LaTeX or Word

A Typst draft `draft.typ` is approved. The venue requires LaTeX. The author provides
`journal.cls`, `journal.bst`, and a submission checklist.

### Freeze the content

- the approved draft version or file hash;
- the `claims.csv` rows for the paper;
- the figure files and captions;
- the equations, symbols, and labels;
- the citations and author order.

### `SUBMISSION.md` excerpt

```markdown
- Venue: [journal]
- Submission format: LaTeX
- Template: journal.cls, journal.bst
- Draft source: draft.typ, commit abc1234
- Build command: latexmk -pdf main.tex
- Limits: 12 pages, 8 figures, 50 references
- Anonymization: yes
- Required statements: data, code, AI use, funding, conflicts
```

### Prompt

> Prepare `draft.typ` for submission. Ask me for the journal class, bibliography
> style, and checklist if they are not in `SUBMISSION.md`. Do not invent a
> template. Freeze the claims, numbers, equations, captions, citations, and author
> order. Port the approved draft into `submission/main.tex`. Do not trust a lossy
> conversion. Build with the recorded command, render every page, and compare the
> final PDF with the approved draft. Report differences in equations, figures,
> tables, references, page limits, and anonymization. Update `SUBMISSION.md`. Do
> not submit.

### What to check

- The final PDF has the same numbers, equations, figures, captions, and references
  as the approved draft.
- The page, figure, and reference limits hold.
- The anonymization and required statements are present.
- The Typst preview is not the submission. The venue template is.

For Word, ask for the venue's `.dotx` or Word template. Use the `docx` skill for
comments, tracked changes, and complex layouts. Do not rebuild the document from
scratch.

## The pattern to reuse

1. Write the question and the non-negotiables first.
2. Turn the work into one task card and one pre-registered check.
3. Record the run and the claim before drafting.
4. Synthesize the claims, not the chronology.
5. Draft from supported claims only.
6. Review for evidence, scope, and AI-specific failures.
7. Close with the next decisive test, not a generic to-do list.
8. For a bilingual paper, keep one claim ledger and one set of numbers.
