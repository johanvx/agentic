# Intake and scoping before the outline

Stage 03 cannot turn a vague start into a storyboard. This intake turns what the author knows into `paper/scope.md`, and, when no survey exists, into a short literature pass. Run it at the start of stage 03, before Phase 1.

The agent's skill catalog reports this skill's absolute directory, so set `BASE` from that directory once per session. The working directory stays the paper repository, which resolves every `paper/...` path.

## Ask about the current state

Do not offer a menu of states. Ask one open question in the author's language:

> 先说说现在的情况，做到哪一步，手头有什么，还缺什么。

Read the answer, then record it in the author's own words. An author may describe the whole idea in one message: accept that, and ask only what is still missing.

The three states below are common examples, not options. A description may combine them, or fit none of them.

| Common example | Typical evidence | What the intake must do |
| :--- | :--- | :--- |
| **Results done, no survey** | Code changes, logs, figures | Extract the claim and the numbers, then run the literature pass to place them |
| **Runs planned** | Code changes, expected numbers, no logs yet | Separate what is measured from what is expected, then plan the stubs |
| **Idea only** | A method seen in one or two papers, no implementation | Establish the gap and the claim, then decide whether the work is ready for an outline |

Two more that appear often: an extension of an earlier paper by the same group, and results produced by a coauthor while the author holds the analysis. Neither changes the questions; both change what counts as existing evidence.

## Decide from five facts, not from a label

After the description, list which of these five facts you have. The missing ones decide the next step.

| Fact | If missing |
| :--- | :--- |
| The claim, in one sentence | Ask for it. No outline without it. |
| The target journal | Ask. Model papers and section order depend on it. |
| What changed in the code, and why | Ask what was implemented and what problem it solved. |
| Which numbers are measured, which are expected | Mark expectations as `[EXP_TODO]`; never write them as results. |
| Whether any literature is known | Run the scoping pass below. |

Record the answer in `paper/scope.md` as the author said it. Do not compress it into a fixed label.

## Ask in batches, at most five questions

Round 1, always:

1. 你改了什么，为什么改？
2. 现在有什么结果，日志、图、表在哪，哪些还只是计划，预期多少？
3. 论文想让读者记住的一句话是什么？
4. 目标期刊是 ANE 还是 PNE？
5. 手头已经有文献吗，还是完全没有？

If the opening message already answers an item, record it and do not ask again. Ask, wait, and read the answer before the next round. Round 2 only when the survey is missing or the claim is unclear:

6. 这个方法与谁比较最合适，你手头有没有想对标的文章？
7. 有没有你喜欢的行文或作图风格的文章，给一两个标题即可。
8. 有没有你欣赏的引言写法，给一篇例文或标题即可。

Never answer these questions for the author. An unknown stays `[USER_CONFIRM]` in `paper/scope.md`.

## Derive keywords, then search

Build two to four keyword sets from round 1. One set per axis:

- **Method:** the numerical method and its variant, for example `Direct 3D MOC CMFD`.
- **Benchmark:** the case the paper runs, for example `C5G7 3D whole core`.
- **Platform:** the hardware and parallelism, for example `CPU MPI OpenMP parallel MOC`.
- **Metric:** the result the paper argues, for example `strong scaling speedup core-time`.

Three ways to get them, use whichever fits the answer:

- infer them from the description and show them for correction;
- ask the author for keywords directly;
- ask a question whose answer yields keywords, for example "和谁比最合适", then derive.

Run the search with the verifier that ships here, at the skill base directory reported in the catalog (requires network access; in sandboxed shells, run outside the sandbox if blocked):

```bash
BASE="<absolute directory of the paper skill, from the skill catalog>"
python3 "$BASE/scripts/bib_lookup_verify.py" search "Direct 3D MOC CMFD CPU parallel" \
  --journals ane,pne,nse --from-year 2018 --limit 20 \
  --out-bib paper/lit/candidates.bib --out-md paper/lit/candidates.md
```

Present candidates grouped as direct baseline, adjacent method, and benchmark, with year and journal. Ask which to keep. Screen titles and abstracts only in this pass. A work compared at abstract level is `[ABSTRACT_ONLY]`; the full-text 12-column matrix stays stage 01.

## Pick model papers

After the journal is known, select two or three papers as models:

- **Structure:** a paper whose section order and contribution statement fit this story.
- **Comparison:** the paper the new work must answer.
- **Figures:** a paper whose figure and table conventions fit the target journal.

Record why each one was chosen. Use them for section order, figure conventions, and table style only. Never copy a claim or a number.

## Output `paper/scope.md`

```markdown
---
journal: "Annals of Nuclear Energy (ANE)"
state: "作者自述的一两句话，例如：代码与 128 核算例已完成，尚无文献调研"
date: YYYY-MM-DD
---

# Scope

## Claim

One sentence the paper must defend.

## What exists

- Code: what changed, in which repository.
- Runs: `logs/...`, `results/...`, which case and core count.
- Figures and tables: paths.

## What is planned

- `[EXP_TODO: E1 | 256-core strong scaling]`, expected result, why it matters.

## Position in the literature

- `[@key]` — one line on what it does and where it stops.
- Gap: one sentence.

## Model papers

- `[@key]` — structure.
- `[@key]` — comparison baseline.
- `[@key]` — figures and tables.

## Model paper introduction anatomy

- P1 — action, citation count.
- P2 — action, citation count.
- ... one line per paragraph of the model introduction.

## Keyword sets used

- ...

## Open questions

- `[USER_CONFIRM]` items, one per line.
```

## Gate

Do not write `paper/outline.md` until `paper/scope.md` exists and the author confirms the claim, the journal, and the model papers. Present the file and stop. A later change to the claim, the journal, or the comparison set reopens this gate and updates the outline.
