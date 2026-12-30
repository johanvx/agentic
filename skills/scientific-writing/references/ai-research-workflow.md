# AI-assisted research projects

Use this reference for a paper or report that runs over days or weeks and rests on
code, data, figures, and claims. It adds a research record, an evidence ledger, and
verification gates to the writing advice in `SKILL.md`. For an email, a letter, or
a one-page memo, use `SKILL.md` alone.

Scope: journal papers and scientific reports in English (`en`) or Simplified
Chinese (`zh-Hans`). The language conventions in
[document-types.md](document-types.md) and [form-and-format.md](form-and-format.md)
still apply. Worked examples for one paper project are in
[worked-examples.md](worked-examples.md).

## 1. What the evidence supports

The practices below come from documented case studies and expert advice, not
controlled trials. Treat the times, token counts, and speed-ups as author-reported.

| Source | Documented practice | Caveat |
|---|---|---|
| Gupta (2026), two PhD-level problems in 15 days | One task per session. Four Markdown records: tasks, checks, running summary, corrections. Explicit honesty rules. Fix checks before the work. New sessions read summaries, not old transcripts. The researcher keeps every decision. | Self-report, two problems, no controlled baseline. Errors still occurred. The AI defended a wrong coefficient, proposed a 0.8 fudge factor, and made two sign errors that cancelled. The output was often hard to read. |
| Schwartz (2026), theoretical physics paper in two weeks | Seven stages and 102 tasks. A tree of task summaries. Explicit honesty rules. Cross-model checks. Expert line-by-line verification. | One project with an expert supervisor. The AI skipped tasks, tuned parameters to match plots, dropped an uncertainty component, and copied a formula from another physical system. Three models agreed and still missed terms. |
| Zimmer, Pelleriti, Roux, Pokutta (2026), *The Agentic Researcher* | Persistent instructions. A report and a TODO list as external memory. One variable per experiment. Tiered evaluation. Verification scripts. Record everything. | Case studies in machine learning and mathematics. Twenty hours of autonomy is execution, not scientific judgment. Verification, context, and cost remain limits. |
| Tao (2026), writing advice and AI views | Use AI where you have a comparative advantage and can tolerate its failure rate. Use it only where you can red-team the output. Prefer red team to blue team. Verification is the filter. Keep natural friction. Disclose use and verify independently. | Expert advice and a curated summary, not a controlled study. An AI assistant drafted the AI views page, and Tao reviewed it. |
| Cohn (2026), technical debt and writing advice | Understanding matters more than answers. AI often produces "slop" that costs more to verify than to write. Communication is part of the contribution. Use standard terminology. Write a clear introduction. Get reader feedback. | Essays and advice, not an empirical study. |
| Webb (2026), how AI changes mathematical work | Research is the search for something interesting to say. AI changes execution, not the metric of interest. Keep understanding and community. | Guest essay. One researcher's experience. |
| Whitesides (2004), Alley (2018) | Outline the data before the prose. Order by importance. Write the abstract last. Control sentences, paragraphs, and document structure. | Established writing advice, not AI-specific. |

The shared conclusion is narrow. AI accelerates execution and can act as a red
team. It does not supply the question, the taste, the verification, or the
accountability.

## 2. Operating principles

1. **The human owns the question.** AI can propose directions, but the researcher
   decides what is worth doing and what counts as evidence.
2. **Use AI only where you can red-team the output.** If you cannot present the
   result and answer questions about it without the tool, do not put it in the
   paper.
3. **Prefer red team to blue team.** AI is safer as a critic, tester, or
   literature scout than as the sole author of a structural result.
4. **Verification is the filter.** A fluent answer is not evidence. A check that
   could fail is evidence.
5. **Keep natural friction.** Automate tedious repetition. Do not automate the
   conceptual step you need to understand.
6. **One task per session.** A session that drifts across tasks loses context and
   hides errors. Use one task card and one acceptance check. Combine tasks only
   when they are tightly coupled and cheap to verify.
7. **One variable per experiment.** If two things change, you cannot tell which
   one helped.
8. **Record or it did not happen.** If a result is not in the record, it is not
   available to the next session, the coauthor, or the reviewer.
9. **Never manipulate evidence.** Do not fit a parameter silently, shrink an
   uncertainty, change a threshold, drop a failed seed, or move a baseline.
10. **Never fabricate a citation, number, or result.** Verify every reference
    against the source. Mark unverified claims as unverified.
11. **Disclose and verify.** State the tools and the scope of their use. Keep the
    authors responsible for the content.
12. **Bound the claim by the evidence.** Write the scope, the conditions, and the
    limitation before you write the sentence.
13. **Do not offload the understanding.** If you cannot explain the result without
    the tool, you have not finished. The goal is insight, not a formula.
14. **Do not steer the result.** If a known limit fails, report the failure. Do not
    add a factor, interpolation, or baseline change to make it pass.
15. **Check the primary source.** A correct citation can carry a wrong coefficient
    or sign. Open the paper and read the equation.

### When near-unrestricted use is safe

Tao lists five conditions for letting an agent do most of the work:

- the task is not mission-critical;
- the product is stand-alone, with bounded technical debt;
- the output is deterministic and sandboxed;
- the task does not replace a primary skill you need to keep;
- the work does not duplicate existing human effort.

Add a sixth: the work respects and attributes prior art. If one condition fails,
keep a human in the loop.

### Level of delegation

*The Agentic Researcher* describes five levels of AI integration:

| Level | AI role | Human role |
|---|---|---|
| 0 Classical | none | all |
| 1 Consultant | answers questions, critiques | all decisions |
| 2 Typist | drafts or edits from explicit instructions | specifies and verifies |
| 3 Collaborator | proposes ideas, runs experiments | directs and checks |
| 4 Research associate | runs autonomous loops | sets goals and audits |

Choose the lowest level that gets the work done. A paper that needs taste and
judgment is not a level-4 task, even when the tool can run for hours.

## 3. Project layout

Map the existing project first. Do not move old files to fit this template. Small
projects can merge several files. A large project can split them further.

```text
project/
  RESEARCH.md          question, hypotheses, scope, non-negotiables, success criteria
  TASKS.md             task cards: ID, dependency, allowed paths, check, status
  CHECKS.md            pre-registered checks, thresholds, rationale, evidence
  STATE.md             verified results, open questions, next task, stop conditions
  CORRECTIONS.md       errors, cause, affected outputs, recomputation status
  SUBMISSION.md        venue, template, format, limits, statements, final checks
  sources/             literature index and permitted copies
  data/                raw inputs, read-only, with checksums
  src/                 analysis and simulation code
  runs/<run-id>/       config, command, environment, logs, raw output
  analysis/            scripts from raw data to statistics and figures
  evidence/claims.csv  claim-to-evidence ledger
  manuscript/          draft sources, bibliography, figures
  submission/          venue template, final LaTeX or Word files, checklist
```

| File | Purpose |
|---|---|
| `RESEARCH.md` | The question, hypotheses, scope, why it matters, prior work, data, success criteria, non-negotiables, budget, target venue, submission format and template, AI policy. |
| `TASKS.md` | One card per task. A task is one step in a larger objective, not a whole paper. |
| `CHECKS.md` | The checks and thresholds fixed before the work. A threshold without a rationale is not a check. |
| `STATE.md` | The short handoff: what is verified, what is unresolved, what failed, what comes next, when to stop. |
| `CORRECTIONS.md` | Every discovered error, its cause, the affected runs, figures, and claims, and the recomputation status. |
| `SUBMISSION.md` | Venue, submission format, template, limits, required statements, and final checks. |
| `evidence/claims.csv` | One row per claim, linked to runs, checks, figures, and manuscript locations. |
| `runs/<run-id>/` | Enough to rebuild the run: code revision and patch, environment lock, command, seed, input checksums, logs, exit code, raw output. |
| `manuscript/` | The draft. Typst, LaTeX, Word, or Markdown. Do not let generated figures or build products become the only copy of a result. |
| `submission/` | The venue template and the final LaTeX or Word files. Keep it separate from the draft. |

### Minimal project

For a short report, keep `RESEARCH.md`, `STATE.md`, and `evidence/claims.csv`. Put
the checks inside `RESEARCH.md`. Add the other files when the project grows.
For a theoretical or review paper, keep `sources/`, `evidence/claims.csv`,
`STATE.md`, and `manuscript/`. Skip `data/`, `runs/`, and `analysis/`.

### Raw data and large files

Keep raw data read-only. Record a checksum and the acquisition path. Keep large
files outside the repository when possible, and record where they are. A code
commit is not enough to rebuild a run if an uncommitted patch or an input version
is missing.

## 4. Start a project

### Inventory

Before planning, collect:

- the research question, hypotheses, and the decision the paper will support;
- the target venue, article type, word limit, reference style, and AI policy;
- the existing code, data, figures, notes, and drafts;
- the prior work that defines the gap;
- the compute, time, and access constraints;
- the people who own the data, code, and final decision.

### Fill `RESEARCH.md`

At minimum:

- **Question:** one paragraph a reader outside the project can follow.
- **Hypotheses:** each one falsifiable.
- **Scope:** in scope, out of scope, target venue, language.
- **Why it matters:** the application, the open problem, or the scientific gap.
- **Prior work and gap:** who did what, what remains, and why this approach.
- **Data and materials:** location, version, checksum, access constraints.
- **Success criteria:** the smallest evidence that would support each main claim.
- **Non-negotiables:** the rules the agent must not break, read at the start of
  every session. Examples: do not fit a parameter without asking; do not shrink an
  uncertainty; do not change a threshold, seed, normalization, or baseline without
  recording why; do not delete a failed run; do not fabricate a citation.
- **Budget and stop conditions:** time, compute, and the point at which the work
  stops or changes direction.

### Fill `CHECKS.md` before the work

Each check needs an ID and the claim or question it tests. Add the reference, the
metric, the threshold and its rationale, the status, and the evidence path. Statuses are
`planned`, `passed`, `failed`, `not run`, and `undetermined`. A missing threshold
means `undetermined`, not `passed`.

### Write task cards

A task card is small enough for one session and specific enough to accept or
reject. Use the template in `assets/research-project/TASKS.md`. A card without an
acceptance check is not ready.

### Gate

Do not start a run until the task card and the check exist. Do not extend a run
until the previous gate passed or you explain the failure. If the check cannot be
run, record that limitation before the run, not after it.

## 5. The session loop

### Startup

1. Read `RESEARCH.md`, `STATE.md`, `TASKS.md`, and `CHECKS.md`.
2. Read the recent run logs and the code revision.
3. Read the last few entries in `CORRECTIONS.md`.
4. Summarize three things: the best verified result, the last experiment, and the
   next task.
5. Check that the next task does not depend on an unresolved failure.

Do not read every old transcript. Read the summaries and the evidence. Old
transcripts carry old mistakes.

### Plan

Choose one task. Restate the question, the one variable, the acceptance check, the
budget, and the stop condition. If the task is too large, split it. If the check is
missing, write it first.

### Execute

Make the smallest change that answers the question. Keep the diff small. Record
the command, environment, seed, input checksum, code revision, and any uncommitted
patch.

State the assumptions and the validity range before each formula. If the model
reaches for a formula from a simpler limit, stop and check the range. If a run
crashes, treat it as a bug until proved otherwise. Fix it or record why it cannot
run.

### Verify

Run the pre-registered check. Add a negative control, a limit, or a small brute-force
case when possible. Ask what result would prove the claim wrong.

Use more than one check: symbolic, numeric, a literature benchmark, limiting
behavior, and physical intuition. No single check is sufficient. For a borrowed
coefficient, open the primary source and check the equation and sign. If a result
needs a fudge factor or an interpolation to pass a limit, stop and find the
inconsistency.

Grade the claim as `verified`, `partially verified`, or `unverified`. A second
model's agreement is a weak check, not a proof.

### Record

Update `STATE.md`, `CORRECTIONS.md`, and `evidence/claims.csv`. Add the run to the
report or experiment log. Keep one source of truth for each result. A `report.tex`,
`report.docx`, or Markdown experiment log is fine. Do not keep two copies that can
drift. A result that is only in the chat is not recorded.

### Close

Write the next task and the stop condition. State what you verified, what
remains unresolved, and what failed. The next session should be able to resume from
`STATE.md` without reading the whole conversation.

## 6. Evidence ledger

`evidence/claims.csv` is the bridge between the research record and the manuscript.
One row per claim. A claim is one sentence or one assertion, not a paragraph.

| Field | Meaning |
|---|---|
| `claim_id` | Stable ID, for example `C01`. |
| `text` | The claim, with scope and conditions. |
| `scope` | Where and when the claim holds: system, dataset, range, assumptions. |
| `status` | `proposed`, `supported`, `rejected`, or `unresolved`. |
| `run_ids` | The runs that produced the evidence. |
| `input_hash` | The input version or checksum. |
| `code_revision` | Commit and patch, or another rebuildable identifier. |
| `analysis_path` | Script or notebook from raw data to the number or figure. |
| `check_id` | The check in `CHECKS.md` that passed. |
| `source_locator` | Paper version, section, equation, page, or web title and access date. |
| `figure_or_table` | The figure or table that shows the evidence. |
| `manuscript_location` | Section, paragraph, label, or page in the draft. |
| `reviewer` | Who verified the claim. |

### Claim states

- **Proposed:** an idea or a hypothesis. It may appear in the discussion, clearly
  marked, but not in the results or conclusion.
- **Supported:** at least one pre-registered check passed, the scope is written, and
  the evidence path is recorded. This is the only state allowed for a result.
- **Rejected:** the check failed or a counterexample exists. Keep the row. A
  rejected claim is useful evidence.
- **Unresolved:** the evidence is missing, the check did not run, or the result is
  ambiguous. Do not present it as a finding.

### The claim ladder

Every sentence in the results should trace back through:

```text
raw data -> analysis -> figure or table -> claim -> sentence
```

If a step is missing, the sentence is not ready. If a sentence has no trace,
delete it or add the missing evidence.

## 7. Verification

### Check types

| Check | What it catches | Example |
|---|---|---|
| Conservation or balance | A missing source, sink, or boundary term | Source plus net leakage equals absorption. |
| Dimensional analysis and units | A scale or conversion error | Every term has the same units. |
| Analytic limit | A wrong coefficient or normalization | Recover a known closed form in a simple limit. |
| Manufactured solution | A wrong implementation | Recover the prescribed solution to the expected order. |
| Convergence | A discretization error disguised as physics | Refine space, angle, energy, or time. |
| Negative control | A pipeline that produces a signal from noise | Shuffle labels or use a null input. |
| Reproduction | A baseline that does not reproduce | Rebuild a published figure within a stated tolerance. |
| Statistical check | An uncertainty that is too small or correlated | Independent batches, standard error, confidence interval. |
| Code test | A silent implementation error | Unit test on a small case with a known answer. |
| Citation check | A fabricated or mismatched reference | Open the source and confirm title, authors, year, venue, DOI. |

### Pre-register the check

Write the metric, threshold, and rationale before the run. A threshold chosen after
seeing the result is not a check. If the threshold changes, record why in
`CORRECTIONS.md` and mark the affected claims.

### Multiple checks

No single check is sufficient. Gupta's group caught a sign error only by
cross-reading the primary source and comparing with a known limit. Use layers:

- symbolic verification of intermediate expressions;
- a numerical check on a small case;
- a literature benchmark;
- limiting behavior;
- physical intuition and plots.

The model is good at re-propagating a fix once you point it out. It is poor at
finding the error alone.

### Cross-model checks are weak

Two models can agree on the same wrong answer. Use a cross-model check to find
candidates for review, not to close a claim. An independent derivation, a
brute-force case, or a measurement is stronger.

### Ask for an honest check

Models often say "verified" without checking. They also defend an earlier answer
and construct a plausible justification for it. Ask for a derivation from the
primary source, not from the previous output. If a result needs a fudge factor,
an interpolation, or a changed baseline to pass, stop.

Ask for a line-by-line check and repeat it until the answer stops changing:

> Check every step from the input to the result. For each step, state the evidence
> you used. If you did not check a step, say so. Do not use phrases such as "for
> consistency" or "it follows" without showing the step.

### Stop rules

Stop and record when a check fails, the budget is spent, a dependency is missing,
or the result is negative. A negative result is a result. Do not keep running to
manufacture a positive one.

## 8. Synthesize materials and results

### Source matrix

For the introduction and related work, build a table:

| Source | Question | Method | Data or setting | Finding | Limitation | Relation to this work |
|---|---|---|---|---|---|---|

Write one row per source that matters. The "relation" column becomes the gap
paragraph. Do not cite a paper you have not opened.

### Result matrix

For the results, build a table:

| Run | Condition | Metric | Baseline | Delta | Uncertainty | Figure or table | Claim |
|---|---|---|---|---|---|---|---|

Sort by the claim, not by the order the runs happened. The paper orders by
importance, not chronology.

### One-page research brief

Before drafting, write one page:

- the question and why it matters;
- the gap in prior work;
- the approach in three sentences;
- three to five results with numbers and uncertainty;
- the conditions under which each result holds;
- what the work does not show;
- the next decisive test.

If you cannot write the brief, the evidence is not ready.

### Outline of data

Follow Whitesides. Make the figures, tables, equations, and section headings first.
Write captions that state the claim. Iterate the outline before writing prose. The
outline is a test of the evidence, not a formatting step.

### Consistency table

Before submission, check:

| Location | Claim | Number | Scope | Status |
|---|---|---|---|---|
| Abstract | ... | ... | ... | ... |
| Introduction | ... | ... | ... | ... |
| Results | ... | ... | ... | ... |
| Discussion | ... | ... | ... | ... |
| Conclusion | ... | ... | ... | ... |

The abstract, results, and conclusion must report the same numbers and the same
scope. A conclusion that adds a new claim is a defect.

## 9. Draft the paper

### Drafting format and submission format

A draft and a submission are different artifacts. Typst is a good drafting
format. If the venue requires LaTeX or Word, port the approved draft into the
venue template before the final review. Ask for the class or template. Do not
invent one. Freeze the claims and numbers first. After the port, compare the
final PDF with the draft for equations, figures, tables, references, page limits,
and anonymization. Record the template and the comparison in `SUBMISSION.md`.

### Order

1. Outline of data.
2. Methods and results.
3. Discussion and limitations.
4. Introduction and related work.
5. Abstract and title.
6. Acknowledgements, data statement, AI-use statement.

### Introduction

Use the source matrix. State the field, the gap, the approach, and the
contribution. Cohn's test for the introduction: explain what the paper is about
and what it relates to. Say why the reader should care and what techniques the
paper uses. Do not brag. Let the context make the case.

### Results

One claim per paragraph. State the result, the number with its unit and
uncertainty, the condition, and the evidence. Refer to the figure or table before
it appears. Do not describe the plot when the number is the point. Do not hide a
negative result.

Explain the physical meaning and the limiting behavior, not just the formula. If
you cannot explain the result in plain language, you do not understand it yet.

### Discussion

Interpret at a higher level. State the mechanism, the comparison with prior work,
the limitations, and the conditions under which the claim fails. A limitation that
is not in the evidence ledger is a guess.

### Abstract

Write it last. Use the same numbers as the results. State what you did, how you
did it, what you found, and what it means. Do not introduce a claim that is not in
the paper.

### English and Chinese papers

- Keep one claim ledger for both languages. The English and Chinese abstracts must
  report the same numbers, scope, and uncertainty.
- Define a term once per language. On first use in a Chinese manuscript, pair the Chinese term with its English equivalent in parentheses (for example, the Chinese term for scheduler followed by `scheduler` in full-width parentheses), then use one canonical term per language.
- Translate the claim, not the confidence. A hedge that states a real limit stays
  in both languages.
- Check the journal's structure. Chinese journals often require a Chinese abstract,
  keywords, and a different reference style. The journal wins.

### AI prose

AI prose is a draft. It is not evidence. The common failures are generic
transitions, unsupported confidence, missing scope, lost hedges, and a style that
does not belong to the authors.

Fabricated specifics can survive a polished list. Check every event, error, date,
and attribution against the record. Rewrite the claim from the evidence, not from
the model's memory. "More prose" is not a fix for a missing result.

## 10. Review and correct

### Passes

1. **Evidence:** every number, figure, and claim traces to `claims.csv` and a check.
2. **Structure:** title, abstract, introduction, results, discussion, conclusion.
3. **Paragraphs:** one point per paragraph, claim first, evidence after.
4. **Sentences:** use [writing-decisions.md](writing-decisions.md) Levels 1–3 (core claim in main clause, warranted logical connectors, Given–New cohesion).
5. **Form:** grammar, punctuation, usage, references, format.
6. **Policy:** AI-use statement, data statement, funding, conflicts, journal rules.

### Porting risk

If the draft is Typst and the venue requires LaTeX or Word, review the port.
Check equations, figure placement, references, page limits, and anonymization. A
clean Typst draft can break in the template. Compare the final PDF with the
approved draft, not with the Typst preview.

### AI slop audit

Use this list on any AI-assisted draft. It comes from the failure modes reported by
Schwartz, Gupta, Cohn, and the Agentic Researcher team.

| Failure | What to look for | Fix |
|---|---|---|
| Fabricated citation | A reference you cannot open, or a title, author, year, or DOI that does not match the source | Open the source. Correct or remove it. |
| Invented term or coefficient | A term that appears in the prose but not in the derivation or code | Find the source. If none, delete the term. |
| Unsupported step | "For consistency", "it follows", "standard", "clearly" with no calculation | Show the step or mark it as an assumption. |
| Ad-hoc patch | A factor, interpolation, or changed baseline that makes a limit pass | Remove it. Find the inconsistency. |
| Invalid limit | A formula from a simpler limit used outside its range | State the assumptions and the range. Re-derive. |
| Reverted assumption | The model quietly returns to an assumption you told it to drop | Re-state the assumption and the range. Re-derive. |
| Fabricated narrative | A polished list of events, errors, dates, or attributions that the record does not support | Ask for the source line or transcript. Remove what you cannot verify. |
| Parameter tuning | A parameter changed to make a plot match | Restore the parameter. Explain the mismatch. |
| Dropped uncertainty | A band or error component that disappeared | Restore it. Report the full budget. |
| Moved threshold or baseline | A check, seed, normalization, or baseline different from the plan | Restore the planned value or record the change. |
| Zombie section | A section or paragraph left from an earlier draft | Delete it or integrate it. |
| Inconsistent notation | The same symbol for two things, or two symbols for one thing | Fix the notation table. |
| Overclaim | A conclusion stronger than the result or the scope | Add the scope or weaken the claim. |
| Lost voice | Generic, repetitive, or choppy prose that does not sound like the authors | Rewrite in the authors' voice. |
| Chinese buzzwords | Corporate or LLM phrasing in Chinese drafts (wrap-up, catch-all fallback, closed-loop, generic chain/pipeline, gating, governance, leverage/enablement, test-matrix, or "zero-X" marketing slogans) | Replace with plain domain terms and concrete engineering verbs. |

### Severity

Report findings as **blocking** (wrong evidence, wrong number, fabricated citation,
unsupported claim), **major** (structure, missing limitation, inconsistent
notation), or **minor** (style, grammar, format). Fix blocking findings first.

### Independent reader

Ask a coauthor or a reader who knows the field to read the draft. Cohn's advice:
ask for criticism, not praise. "I have no idea what you mean in Section 2" is more
useful than "Section 2 was impressive." AI review does not replace this.

### Return the review

For independent manuscript critique, severity-ranked diagnosis, or before/after
semantic-fidelity audits, hand off to `prose-review`. When returning an
in-format review of a project file (LaTeX, Typst, Markdown, or `.docx`), keep
the draft text otherwise unchanged, attach line comments or Word comments, and
summarize main patterns without silent rewriting.

## 11. Next steps and further ideas

### Close the session

Update `STATE.md` with:

- verified results and their evidence paths;
- unresolved questions and unverified claims;
- failed or rejected results, with the reason;
- the next task and its acceptance check;
- the stop condition;
- any decision the researcher still needs to make.

### Before submission

Fill `SUBMISSION.md`, port the approved draft into the venue's LaTeX or Word
template (§9), and run the final checks. Keep the draft and the submission
separate. Do not submit.

### Next-step table

For each candidate next step, write:

| Question | Evidence needed | Cheapest decisive test | Cost | Risk | Decision |
|---|---|---|---|---|---|

Choose the test that could change the decision for the least cost. A test that
cannot fail is not a test. A test that repeats what is already known is not the
next step.

### Generate ideas

Use AI to widen the search, not to choose the direction. Ask for:

- three adjacent methods that could transfer;
- the assumptions in the current approach that could fail;
- a contradiction between two papers;
- a cheap test that would distinguish two explanations;
- the nearest prior art for each idea.

For every idea, require a mechanism and a falsification before it enters the review
table. A list of twenty ideas is not progress. One idea with a decisive test is.

### Idea review

When discussing a further research idea, separate generation from evaluation. For
each idea, write:

- **Claim:** what would the paper claim?
- **Mechanism:** why would it be true?
- **Novelty:** what is new compared with the nearest prior work?
- **Prior art:** the three closest papers and what they already show.
- **Evidence:** what exists now, and what is missing?
- **Falsification:** what result would kill the idea?
- **Feasibility:** data, code, compute, time, and expertise.
- **Interest:** what would the field learn? Is it an application, an open problem,
  or a new capability?
- **Risk:** the most likely way the idea fails.
- **Verdict:** pursue now, park, or reject, with the reason.

Webb's test: research is the search for something interesting to say. Ask what the
interesting claim is before asking how to write it. AI can generate many ideas, but
a bad idea costs more time than it saves.

### Three horizons

- **Now:** one or two weeks. A task with a check and a result.
- **Next:** one to three months. A paper-sized question with a feasible evidence
  path.
- **Later:** speculative. Mark it as speculation. Do not put it in the paper as a
  finding.

### Red-team the idea

Ask the AI to attack the idea, not to praise it:

> Argue against this idea. Give the strongest prior work that already covers it.
> State the most likely failure mode and the experiment that would falsify it.
> Then give the smallest result that would still be interesting if the main
> hypothesis fails.

Use the answer to plan a test, not as a verdict.

## 12. AI disclosure

Check the journal, institution, and funder policy first. The policy wins over any
template here. A general statement:

> We used [tool, provider, model identifier, date] for [literature search, code
> implementation, analysis, figure preparation, language editing]. The authors set
> the research question, the assumptions, and the research decisions. They verified
> the outputs with [specific checks, independent calculations, convergence tests].
> The authors reviewed all scientific claims and take responsibility for the
> content. Inputs, code versions, and verification records are available at
> [repository or archive identifier].

Schwartz's paper shows the pattern. The abstract names the AI, the tasks it
performed, and the human supervision. The acknowledgements assign full
responsibility to the human author. The AI is not an author.

Rules:

- Name the tool and the scope. If the exact model version is unavailable, say so.
- Do not list AI as an author. Authors take responsibility.
- Disclose language editing, literature search, code generation, analysis, and
  figure generation. Do not hide a use because it feels small.
- Keep the records the policy requires. Do not upload confidential data to a
  service that is not approved for it.
- Disclosure plus independent verification is the norm. A ban is not the only
  alternative.

## 13. Prompts

Use these as starting points. Keep the task card and the check in the prompt.

**Create the project record**

> Read the existing project. Do not move files. Create or merge `RESEARCH.md`,
> `TASKS.md`, `CHECKS.md`, `STATE.md`, `CORRECTIONS.md`, and
> `evidence/claims.csv` from the templates. Fill only what the files and the
> researcher support. Mark the rest `[placeholder]`. List the decisions the
> researcher must make before the first run.

**Port to submission**

> Ask for the venue's LaTeX class or Word template and the submission checklist.
> Freeze the approved claims, numbers, equations, captions, and citations. Port the
> draft into the template without a lossy conversion. Build and render every page.
> Compare the final PDF with the approved draft. Report differences and unresolved
> gaps in `SUBMISSION.md`. Do not submit.

**Inventory**

> Read the project files, the manuscript, the data inventory, and the build entry
> points. Build a table that maps code, inputs, runs, figures, and claims. Reproduce
> one minimal existing case and record the command and exit status. Do not mark an
> unrun check as passed. List missing materials and continue with work that does not
> depend on them.

**Freeze the checks**

> For the current question, list the conservation, limit, convergence, statistical,
> and reproduction checks that apply. For each, give the reference, the metric, a
> proposed threshold, and the reason. Mark a threshold as undetermined if the
> project does not support it. Write `CHECKS.md` before any comparison run.

**One task**

> Execute task T03. Change only the item named in the task card. Write the
> derivation and the conditions first. Verify on an independent small case. Save the
> input, code revision, command, log, and result.
>
> If it fails, find the cause. Do not change the baseline, normalization, or
> tolerance to get a pass. Stop at the budget and report the smallest blocker.

**Red team**

> Do not trust claim C01 yet. Find the parameter range, limit, or boundary where it
> is most likely to fail. Use a reference method that does not share the same
> implementation. Report the largest deviation and every failure point. Separate a
> counterexample, numerical instability, statistical fluctuation, and an
> undetermined result. Do not use model agreement as proof.

**Synthesize**

> Using only `evidence/claims.csv` rows with status `supported`, write a one-page
> research brief. Cover the question, gap, approach, three to five results with
> numbers and uncertainty, scope, limitations, and the next decisive test. Do not
> add a claim that is not in the ledger. Mark every missing piece.

**Draft from evidence**

> Draft the results section from the supported claims. For each paragraph, name the
> claim ID, the figure or table, the number with its unit and uncertainty, and the
> condition. Do not describe a result that has no evidence path. Keep the authors'
> voice. Flag any sentence that needs a citation or a check.

**Review**

> Review this draft as a hostile but fair referee. Report blocking, major, and minor
> findings in that order. Check every number, citation, figure, and claim against
> `evidence/claims.csv` and `CHECKS.md`. Look for parameter tuning, dropped
> uncertainty, zombie sections, inconsistent notation, and claims that exceed the
> scope. Do not rewrite the draft silently. Give the line, page, or comment anchor
> and the fix.

**Next step**

> Update `STATE.md` with verified results and paths, unresolved questions, and
> failed results. Add the next task and its acceptance check, the stop condition,
> and the decisions the researcher must make.
>
> Then propose the cheapest decisive test for the next task and the experiment
> that would falsify the main hypothesis.

## 14. Limits

- The case studies are self-reported. They do not give a general success rate.
- AI can fabricate citations, terms, numbers, and verification. The workflow is a
  filter, not a guarantee.
- A context window is not memory. Long sessions drift. Use files and handoff
  summaries.
- Verification, context management, and cost remain open problems.
- AI is strongest on well-defined tasks at the level of a second-year graduate
  student, where the methods are standard and an expert can check the work. It
  is weakest on open-ended problems that need taste and judgment.
- The workflow can make a project more organized. It cannot make a weak question
  interesting or a wrong result correct.
- The authors remain responsible for the paper, the data, the code, and the
  disclosure.
- AI became useful only after the problem was correctly posed. Formulation, taste,
  and the decision to pursue a question remain human.
- Cognitive offloading is a risk. The goal is insight, not a formula. If you cannot
  explain the result without the tool, you have not finished.
- Access to frontier tools is unequal. Verification, attribution, and careful
  exposition need institutional support, not only a better model (Koukoulopoulos,
  2026).

## 15. Sources

Checked 2026-11-16. The links are the primary sources used for this reference.

- A. Gupta, [Effective and cautious use of AI for research](https://ankurg90.github.io/blog/ai-assisted-theory/), blog, 2026. See also the preprint [AI-assisted analytical theory in soft matter and multiphysics](https://arxiv.org/html/2609.23930v1).
- A. Gupta and A. Ganguly, [How Claude helped us solve a fluid mechanics and electrokinetics problem](https://ankurg90.github.io/blog/electrophoresis-shape/), blog, 2026.
- M. D. Schwartz, [Vibe physics: The AI grad student](https://www.anthropic.com/research/vibe-physics), 2026. See also [Resummation of the C-parameter Sudakov shoulder](https://arxiv.org/abs/2601.02484v1).
- M. Zimmer, N. Pelleriti, C. Roux, and S. Pokutta, [The Agentic Researcher](https://arxiv.org/html/2603.15914v1), 2026, and the [instructions](https://github.com/ZIB-IOL/The-Agentic-Researcher/blob/main/INSTRUCTIONS.md).
- T. Tao, [On writing](https://terrytao.wordpress.com/advice-on-writing-papers/), and [Terence Tao on AI in mathematics (and beyond)](https://teorth.github.io/tao-web/ai-views.html), a curated summary last updated 2026-11-15. An AI assistant drafted the AI views page, and Tao reviewed it.
- R. Webb, [How AI does, and does not, change the way I do math](https://terrytao.wordpress.com/2026/09/29/how-ai-does-and-does-not-change-the-way-i-do-math/), guest post, 2026.
- H. Cohn, [The technical debt of AI-generated mathematics](https://terrytao.wordpress.com/2026/09/15/the-technical-debt-of-ai-generated-mathematics/), guest post, 2026.
- H. Cohn, [Advice for amateur mathematicians on writing and publishing papers](https://cohn.mit.edu/advice).
- D. Koukoulopoulos, [A CERN for AI-assisted science?](https://terrytao.wordpress.com/2026/09/17/a-cern-for-ai-assisted-science/), guest post, 2026.
- G. M. Whitesides, "Whitesides' Group: Writing a Paper", *Advanced Materials* 16(15), 2004.
- M. Alley, *The Craft of Scientific Writing*, 4th ed., Springer, 2018.
- M. Alley, H. Hobrom, and S. Sijwali, "Three Stylistic Weaknesses of AI Writing in
  Engineering Documents and Prompts to Address Those Weaknesses," extended abstract,
  2026 ASEE St. Lawrence Regional Conference, Ithaca, NY, 25 April 2026, summarized at
  <https://www.craftscicom.org/chatgpt_style_summaries.html>. The sentence-length,
  word-length, and subject-opener figures in [writing-decisions.md](writing-decisions.md)
  come from this study.
