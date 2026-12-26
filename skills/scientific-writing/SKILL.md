---
name: scientific-writing
description: Draft, revise and proofread scientific and engineering documents combining Michael Alley's clear writing principles with Edward R. Tufte's high data-ink, zero-chrome typography - emails, letters, memo and design reports, laboratory reports, research papers - in English and Simplified Chinese, with LaTeX or Word for submission and Typst (sci-propos-writing 0.2.0) for drafting. Use also for grammar, punctuation and usage questions, AI-use statements, and reviews of a draft returned in its own file format. For a reactor physics journal manuscript with code, data and builds, use the `paper` skill instead.
compatibility: LaTeX; Word templates (report-en.dotx, report-en-letter.dotx, report-zh.dotx) and python-docx (via uv) for .docx; Typst 0.15 with sci-propos-writing 0.2.0 for drafting and preview; poppler (pdftoppm) and LibreOffice to render and check pages; Python (uv) for analysis scripts. Emails need nothing.
---

# Scientific writing

This skill helps engineers and scientists write documents that readers can
use: emails, letters, memo and design reports, laboratory reports and
research papers. It pragmatically combines Michael Alley's *The Craft of
Scientific Writing* (4th ed., Springer, 2018) on prose clarity and structure
with Edward R. Tufte's visual-display principles: high data-ink ratio,
zero-chrome layout, direct labeling, small multiples, and high-density
technical briefs. Every writing decision concerns **content**, **style**
(how the content reaches the reader) or **form** (grammar, punctuation,
usage, format). We assume the content belongs to the author; this skill works
on style, form, and organization.

| Output | Where |
|---|---|
| Email, short message | In the conversation, plain text ready to paste ([references/document-types.md](references/document-types.md)) |
| Letter, memo, internal report | LaTeX, Word, or Typst ([references/building-documents.md](references/building-documents.md)) |
| Journal or conference paper | LaTeX with the venue class or Word with the venue template ([references/building-documents.md](references/building-documents.md)). Typst is for drafting only. |
| A paper or report with code, data and figures over several sessions | The `paper` skill for a journal manuscript; §9 for a smaller record |
| A review of someone's draft | In the draft's own format: Word comments, a marked Typst or LaTeX file, suggestions in Google Docs (§7) |

## 1. Find the tools first

For LaTeX, use the project's class, bibliography style, and build command. The
Word templates and the Typst package live in the **`sci-propos`** repository; the
Typst package isn't on Typst Universe yet.

1. **LaTeX.** Use the project's class (or the journal's template), bibliography
   style, and build command. Keep the existing preamble, macros, labels, and
   citation keys. Do not convert an existing `.tex` project to another format. If
   the project has no class, use a standard article or report class.
2. **Word.** If the project already has a `.docx`, use it and keep its styles.
   Otherwise, use `word/report-en.dotx` (A4), `word/report-en-letter.dotx`
   (US Letter), or `word/report-zh.dotx` (Simplified Chinese A4) in the
   checkout.
3. **Typst.** Use Typst for drafting and preview. Before submission, port the
   approved draft to the venue's LaTeX class or Word template ([references/building-documents.md](references/building-documents.md)). Do not
   submit a Typst manuscript unless the venue accepts it. Compile a two-line file:
   `#import "@preview/sci-propos-writing:0.2.0": *` then `#show: report`.
   If the package is missing, look for a `sci-propos` checkout in the user's
   folders and run `./scripts/install-local.sh` from its root (macOS/Linux
   symlinks `core/`, `presentation/`, `writing/`, and `poster/` into Typst's
   local `preview/sci-propos-<name>/0.2.0/` folder; on Windows, copy or symlink
   them to `%APPDATA%\typst\packages\preview\sci-propos-<name>\0.2.0\`). Ask
   before modifying system folders.
4. **Nothing found?** Ask for the repository, or build from the rules in
   this file and say so.

Work files go in the session scratch directory (when available) or the project's `tmp/` folder. For Python steps use `uv`
(`uv run --no-project --with python-docx ...`); if `uv` is missing, stop and ask.

## 2. Before writing: audience, purpose, occasion

Settle these first; ask only for what the request and files don't say.

- **Audience:** who reads, what they already know about the work, and how
  they will read (on a phone, skimming, forwarding, filing).
- **Purpose:** inform, request, persuade, instruct, record. How much
  persuasion does the reader expect?
- **Occasion:** length, formality, format, deadline, politics. A course or
  journal format wins over this skill's defaults.
- **Language:** English (`en`) and Simplified Chinese (`zh-Hans`) are built
  into `sci-propos`. General prose and structure rules still apply to other
  languages (such as French or Traditional Chinese), which are outside
  `sci-propos`'s built-in locales. Language-specific conventions are in
  [references/document-types.md](references/document-types.md) and
  [references/form-and-format.md](references/form-and-format.md).
- **AI policy:** ask whether the course, employer or journal has one, and
  follow it (§3).
- **Placeholders:** never invent names, numbers, sources or results. Mark
  what the author must supply as `[placeholder]`.

## 3. AI use and integrity

Alley's position, which this skill follows: AI helps most in revising and
in summarizing trusted documents, and least in drafting important technical
text, where it tends to lose precision.

- **The author does the thinking.** For important documents (a paper, a
  thesis chapter, a proposal), encourage the author to draft and use this
  skill to revise. Drafting is where writers find out what they think.
- **Good uses:** revise a human draft toward a stated goal; summarize a
  trusted document; tighten to a page limit; polish a second-language
  draft; proofread. After each, check nothing essential was cut.
- **Precision check, every time.** Compare the output with the source,
  above all the **first sentence (scope)** and the **last sentence (next
  steps)**, where AI summaries most often go wrong.
- **Never invent a citation, a number or a result.** Verify every
  reference against the source before it goes into a document.
- **Accountability and disclosure** (Nature Portfolio's policy): the
  authors stay responsible for everything; AI is never an author; language
  polishing is fine, drafting summaries needs oversight and disclosure,
  fabricated data or citations and undisclosed AI reasoning are not
  allowed. Offer a short statement when disclosure is expected, for
  example: "We used [tool] to check grammar and to shorten Section 3. The
  authors wrote and verified all content."

### 3.1 Use AI where you can red-team it

Tao's test is the one to apply before a task, not after: if you could not
present the output and answer questions about it without the tool, it is not
ready for the paper. Use AI where you have enough expertise to check the
result. Prefer it as a critic or tester (red team) over a structural author
(blue team). Verification is the filter that makes an unreliable tool useful.
Keep the natural friction of the conceptual step. Automate the tedious part.

AI helps least where you are most practiced. It helps most in the middle band,
where you have enough competence to check the work but little practice at the
task. The acceptable failure rate depends on the task. A literature scout that you
will verify can fail often. A number in the abstract cannot. For a multi-session
paper project, use the `paper` skill.

## 4. How this skill writes (and checks its own text)

Alley, Hobrom, and Sijwali rewrote student reports from one engineering course
and compared the AI summaries with the originals. The AI sentences were longer
(22.2 against 19.9 words), their words longer (6.1 against 4.9 characters), and
85 % of them opened with the subject. So everything this skill writes, and every
revision it proposes, meets these targets:

1. **Mean sentence length under 20 words**, with real variety: some of 10
   words, some of 25. Do **not** stack 4–6 choppy simple sentences when they
   carry a contrast, concession, or causal link—combine related clauses so the
   logical hierarchy stays visible.
2. **Short, plain words.** Prefer verbs to abstract nouns: "identify", not
   "identification"; "portable", not "portability" (while keeping concise
   shell nouns such as "this increase" or "these constraints" when they
   compress prior information for cohesion).
3. **Vary the openers.** At most about half the sentences start with the
   subject. Use the openers of §5.5, choosing the one that states the real
   link: cause, contrast, purpose, time.
4. **Few participial phrases**, at the start or the end of a sentence.
   Avoid trailing ", enabling …", ", ensuring …", ", highlighting …".
5. **"We"** where the writers did the work.
6. **Precise scope:** say what the document did, not what the project will
   do.

Measure, don't guess, when the text matters. A quick check (paste the text
into `tmp/text.txt`):

```sh
uv run --no-project python - <<'EOF'
import re, statistics as st
t = open("tmp/text.txt", encoding="utf-8").read()
s = [x for x in re.split(r"(?<=[.!?])\s+", t) if len(x.split()) > 2]
w = re.findall(r"[A-Za-z]+", t)
print("sentences", len(s), "mean words", round(st.mean(len(x.split()) for x in s), 1))
print("letters per word", round(st.mean(len(x) for x in w), 2))
# The study cited in §4 reports characters per word, so this number serves as a
# trend between drafts, not as a comparison with its 6.1 against 4.9.
subj = sum(bool(re.match(r"(The|This|These|A|An|It|We|Our|[A-Z][a-z]+ (is|are|was|were))\b", x)) for x in s)
print("share opening with a subject (rough)", round(subj / len(s), 2))
EOF
```

## 5. Style

### 5.1 Precision and clarity

- Choose the exact word; give the number and its unit; keep terms
  consistent (one thing, one name).
- Prefer standard notation and terminology. If you introduce a new term or
  symbol, relate it to the standard one and define it before first use.
- Avoid needless complexity: unexplained abbreviations, long noun stacks,
  words such as "utilize" for "use".

### 5.2 Ambiguity, reference, and shell nouns

- Never let **"this"** or **"these"** stand alone: pair them with a **shell
  (carrier) noun** that summarizes the preceding specifics ("this increase",
  "this bottleneck", "these estimates") to tighten cohesion.
- **Cross-paragraph reference boundary:** never rely on vague anaphors such as
  "the same ..." or an unanchored "also" across a paragraph break, subheading,
  or intervening sentence on another topic—name the referent explicitly or
  write one self-contained clause.
- Place **"only"** next to what it limits.
- Use **"it"** sparingly, and only when the antecedent is clear.
- Put a **comma after an introductory phrase or clause**.
- Complete every comparison: "higher than with chlorine".

### 5.3 Energy

- Put the main verb early; prefer active voice and first person where
  they help ("We measured…").
- Concrete nouns over abstract ones.
- Cut needless words: "in order to" → "to"; "due to the fact that" →
  "because". Challenge every *-ability*, *-ize*, *-ization*.
- Don't call anything "obvious" or "clearly".

### 5.4 Begin with the familiar (Given–New and entity anchoring)

Follow **Given–New (Theme–Rheme)** progression: open each sentence with
familiar context from the previous sentence or shared domain knowledge, and
place new information at the end. Define unavoidable unfamiliar terms at first
use, map long sections, and anchor illustrations in what the reader already
knows. When a document uses recurring identifiers across sections (for example,
hardware models paired with architecture generations, benchmark parameters, or
measurement tools), anchor the mapping once at first appearance so later
sections never introduce an unanchored alias.

### 5.5 Sentence organization and connecting ideas

Apply a **four-step sentence rule** before accepting any complex sentence:

1. **Put the core claim in the main clause.** Never bury the main finding or
   primary reason inside a non-restrictive `which` clause or a flat `and` verb
   chain; demote background actions and methods to prepositional phrases,
   `by -ing`, `to`-infinitives, or past-participle modifiers.
2. **Match the connector to the actual relation.** Strictly distinguish
   **cause** (`because`), **purpose or design choice** (`to serialize ...`),
   **concession** (`although`, `despite`), **contrast** (`whereas`, `in
   contrast`), and **partial/contributing attribution** (`helped limit`, `may
   help explain`). Never force `because` for an engineering design choice or
   one contributing factor among several, and never fabricate logic not
   supported by the evidence.
3. **Post-modify long modifiers and make implicit links explicit.** Place long
   relative, participial, or prepositional modifiers *after* the head noun
   rather than stacking pre-modifiers; state implicit cause, purpose, or
   contrast explicitly instead of juxtaposing bare facts.
4. **Check boundaries.** Verify logical subjects (no dangling modifiers),
   modifier attachment, and split overcrowded sentences.

Begin each sentence so it links to the one before. Sentence openers that
make connections (Alley's handout):

| Kind | Openers |
|---|---|
| Basic | subject; prepositional phrase ("In the second test, …"); adverb ("However, …"); dependent clause ("Because the flow separated, …"); infinitive phrase ("To reduce the loss, …") |
| Sophisticated | gerund phrase ("Measuring the loss directly …"); participial phrase, sparingly; correlative pair ("Not only …, but also …"); clause as subject ("What we found was …") |
| Occasional | double clause ("The higher the speed, the larger the loss"); a question; an appositive; an adjective phrase |

Transitions by function: **continuation** (also, in addition, therefore, as
a result, consequently); **pause** (in other words, for example, in
particular, likewise); **reversal** (however, in contrast, conversely, that
said, granted, alternatively).

### 5.6 Organization, paragraph coherence, and IMRaD boundaries

- **Title:** specifies the scope: the field first, then what separates the
  work from others. Keep the small words that show relations. Name special
  document types ("progress report"). A sentence title suits some fields
  when the work has one takeaway.
- **Introduction:** what the work is (scope and limitations), why it
  matters (show it: for curiosity-driven work, raise the question), the
  background needed (in research, a literature review that credits others
  and shows the gap), and a map of the document.
- **Middle and paragraph coherence:** logical and persuasive; stages in groups
  of two to four; parallel headings; never a lone subsection; paragraphs mostly
  7–11 lines, none over 15. Open every paragraph with a **topic sentence**
  (`Topic + Controlling Idea`) whose scope covers the *entire* paragraph—avoid
  broad macro-background openers before pivoting, and never let a narrow topic
  sentence omit a second topic introduced later in the same paragraph. Check
  macro flow with a **reverse outline** (extracting each paragraph's topic
  sentence or each section's one-line claim and reading it alone).
- **IMRaD section boundaries and tense:**
  - *Methods:* reproducibility-first, no findings mixed in; when
    forward-referencing a later Results figure or table to explain a protocol,
    keep the main clause on the *method* rather than making the Results table
    the subject.
  - *Results vs. Discussion:* separate objective measurements from mechanistic
    interpretation; state limitations without undermining authority.
  - *Conclusion:* summarises the middle and looks ahead; **no new data, new
    claims, or citations**; reaches a plateau, not a peak. Enforce **certainty
    conservation**: never upgrade hedged body claims (e.g., "point to", "helped
    limit") into unqualified absolutes ("limited", "proved") in the abstract or
    conclusions.
  - *Tense discipline:* use past tense for executed procedures and empirical
    measurements, and present tense for permanent mathematical/hardware
    definitions or general takeaways; stay consistent within each scope.

### 5.7 Emphasis and summaries

- Emphasize by wording, repetition (an important result up to three
  times: summary, middle, conclusion) and placement (first and last
  positions).
- An **informative summary** gives the results with numbers: what was
  done, how, what was found, what it means. A **descriptive summary** only
  lists contents; avoid it in reports and papers. A summary stands on its
  own; write it last.
- Move long secondary material to **appendices**, each with a beginning,
  middle and end, each mentioned in the text.

### 5.8 Illustrations, equations, and zero-chrome typography

- Refer to every figure and table in the text before it appears, and say
  what to notice.
- Maximize the **data-ink ratio** (Tufte): prefer direct curve and point labels
  over detached legends, use **small multiples** (`cols` in Typst) for
  side-by-side comparison across conditions, and format tables as clean
  three-line booktabs tables with tabular numerals.
- Captions: an identifying phrase, then one or two sentences on the key
  details. Figure captions below, table titles above.
- Equations belong to the sentence: punctuate around them and define
  every symbol after them ("where *h* is …").
- **Zero-chrome restraint (avoid AI-style decoration):** default to pure-black
  ink (`#141414`) on white paper (`#ffffff`) with low-chroma neutral grays,
  optionally adding one institutional accent color (`accent: rgb("#...")` or
  `--accent HEX`) restricted to structural anchors. Never add decorative title
  underlines, colored side-stripe cards, dashed boxes, pill badges, accent-colored
  bold/italic body text, or lengthy green instructional placeholder copy.

## 6. Document types, form, format, and build references

Read the targeted reference before drafting a specific document type, auditing grammar/format, or compiling a build:

- **Document types (emails, letters, memo/design reports, lab reports, research papers, instructions & proposals):** [references/document-types.md](references/document-types.md)
- **Form and format (grammar, punctuation, usage, citations, typography, and language conventions):** [references/form-and-format.md](references/form-and-format.md)
- **Building documents (LaTeX, Word, Typst `sci-propos-writing`, porting draft to submission):** [references/building-documents.md](references/building-documents.md)
- **Worked examples:** [references/worked-examples.md](references/worked-examples.md)

## 7. Proofreading and reviewing

1. **Ask what kind of review** if unclear: a light proofread, a style
   edit, or a full review. Respect the author's voice; never rewrite
   silently.
2. **Read in passes and tier by priority:** (1) **High priority** — macro
   coherence (reverse outline, topic-sentence scope), IMRaD section boundaries,
   Given–New / entity anchoring, and cross-section certainty conservation;
   (2) **Medium priority** — sentence focus (core claim in main clause),
   explicit logical relations (no forced single-cause `because`), and cohesion
   (shell nouns, combining choppy simple sentences); (3) **Low priority** —
   register, precision, grammar → punctuation → usage ([references/form-and-format.md](references/form-and-format.md)), and format.
3. **State reason, method, and full before/after sentences:** name the rule in
   every item, explain the issue and revision method concisely, and show the
   **full original sentence(s) and full revised sentence(s)** side by side so
   the author can judge logical strength and scope directly.
4. **Return the review in the file's own format:**
   - **.docx:** Word comments anchored to the words concerned
     (python-docx 1.2: split the problem into its own run, then
     `document.add_comment(run, text=…, author="Reviewer", initials="R")`);
     tracked changes only when asked. Keep the text otherwise unchanged.
   - **Typst, LaTeX, Markdown:** a copy with comments at the lines
     concerned (`// REVIEW: …`, `% REVIEW: …`, `<!-- REVIEW: … -->`), plus a
     short list of findings by line in the reply.
   - **Google Docs:** suggestions or comments through the connected app,
     if there is one.
   - **Pasted or section-by-section text (including redacted drafts):** return
     the priority-tiered list with full before/after sentences in the reply;
     for multi-section reviews done one section at a time, establish a short
     reverse outline upfront, track cross-section terminology and certainty
     across turns, and review the abstract/summary last.
5. **Check your own suggestions** against §4: they must be shorter and
   plainer, not longer.
6. **Summarize** the review in a few lines: the main patterns (for
   example, "subject openers in 80 % of sentences; three comma splices")
   and what to fix first.

### 7.1 Auditing an AI-assisted draft

AI-assisted drafts fail in characteristic ways. Check these before a style pass:

- **Trace every number and claim** to the project's ground truth and the check
  that supports it: `paper/context/` under the `paper` skill, or the claim ledger
  of §9. A number without a path is a defect.
- **Open every citation.** Confirm title, authors, year, venue, and DOI.
- **Look for parameter tuning.** A parameter changed to make a plot match is not
  a result.
- **Look for an ad-hoc patch.** A factor, interpolation, or changed baseline that
  makes a limit pass is not a result. Find the inconsistency.
- **Check validity ranges.** A formula from a simpler limit may be invalid outside
  it.
- **Check every borrowed coefficient and sign** against the primary source.
- **Use more than one check.** Symbolic, numeric, a literature benchmark, limiting
  behavior, and physical intuition. No single check is sufficient.
- **Check the narrative.** A polished list of errors, dates, or attributions may
  be fabricated. Ask for the record.
- **Check the uncertainty budget.** A dropped band or error component is a
  blocking defect.
- **Compare thresholds, seeds, normalization, and baselines** with the check
  record and the question statement named in §9.
- **Find zombie sections**, repeated paragraphs, and notation that drifted.
- **Compare the abstract, results, and conclusion.** They must report the same
  numbers, scope, and certainty (hedging strength).
- **Ask for a line-by-line check** and repeat it. A model that says "verified"
  has not necessarily checked.
- **Ask an independent reader.** AI review does not replace a coauthor or a
  referee.

If the draft is Typst and the venue requires LaTeX or Word, add a porting-risk
check: equations, figures, references, page limits, and anonymization ([references/building-documents.md](references/building-documents.md)).

The full failure table is in
[references/ai-research-workflow.md](references/ai-research-workflow.md) §10. The
red-team prompts are in its §11 and §13.

## 8. Workflow and checks

For a paper with code, data, and multiple sessions, use the `paper` skill, which
owns the repository layout, the ground truth, and the gates, before the document
workflow below.

1. Settle audience, purpose and occasion (§2), and the format.
2. Outline before prose for anything longer than a page; for papers, an
   outline of the data ([references/document-types.md](references/document-types.md)).
3. Draft, or revise the author's draft; write summaries and abstracts last.
4. If the draft is Typst and the venue requires LaTeX or Word, port it into the
   venue template ([references/building-documents.md](references/building-documents.md)) before the build.
5. Build; inspect the PDF directly if supported, or render every page to PNG
   (`pdftoppm -r 60 -png doc.pdf tmp/p`; for Word, convert a copy with
   `soffice --headless --convert-to pdf`) and open each image with the
   file-read tool. If you can't view images, ask the user to check.
6. Check, before delivering:
   - the title specifies the scope; the summary is informative, with
     numbers, and stands alone;
   - the reverse outline reads coherently; every paragraph's topic sentence
     covers the full paragraph; the conclusion adds no new evidence and
     conserves body-text certainty;
   - every figure and table is mentioned before it appears, with captions
     in the right place;
   - every number has a unit and a source; every citation is verified; no
     invented content; placeholders are marked;
   - sentences average under 20 words without choppy simple-sentence stacks;
     core claims sit in main clauses; logical connectors match evidence
     strength (no forced single-cause `because`); openers vary; no standalone
     "this" or ambiguous cross-paragraph "the same"; no comma splices or
     dangling modifiers;
   - the format and language conventions in [references/document-types.md](references/document-types.md) and [references/form-and-format.md](references/form-and-format.md), or the course's or
     journal's own;
   - an AI-use statement where one is expected.

## 9. Projects that run over several sessions

A journal manuscript with code, data, and figures belongs to the `paper` skill.
That skill owns the repository layout, the ground truth in `paper/context/`, the
stub vocabulary, and the gates. Load it instead of rebuilding that structure
here. The same holds for an ANE/PNE submission, a reviewer audit, and a Word or
`elsarticle` build.

For a report, a lab notebook, or a research note that has no manuscript
pipeline, keep the applicable rules of §3 and add three small records:

1. **A question and a check.** Write the question, the acceptance check, and
   the stop condition before the run.
2. **A claim ledger.** One row per claim: scope, source path, check, and status
   (`proposed`, `supported`, `rejected`, `unresolved`). Only a `supported` claim
   reaches the results or the conclusion.
3. **A correction log.** Record every error, its cause, the affected outputs,
   and whether they were recomputed.

Do not fit a parameter without asking. Do not shrink an uncertainty or drop an
error component. Do not delete a failed run. Do not present an unverified claim
as a finding. If a known limit fails, say so.

For the next step, ask for the interesting claim, the cheapest decisive test,
and the cost. The case studies behind these rules, and the full failure table
that §7.1 applies, are in
[references/ai-research-workflow.md](references/ai-research-workflow.md).

## Related skills

`paper` runs the gated pipeline for an ANE/PNE reactor physics manuscript:
literature matrix, ground truth from solver logs, concise 2–3 page advisor
overview (or optional bilingual storyboard), audit, three-pass revision, and
DOCX or `elsarticle` build. Use it when the document is
a journal manuscript with code and data behind it. This skill still supplies the
style, grammar, and format rules that the manuscript has to pass.

If you have `scientific-presentation` and `scientific-poster`, use them for talks
and posters on the same work. All three share the minimalist `sci-propos` 0.2.0
style and pure-black (or single-accent) palette.

`docx` handles complex Word edits, tracked changes, and comments. Use it for a
`.docx` that needs more than a text edit.

## Sources

The text paraphrases the sources. It reproduces no text or templates from them.

- M. Alley, *The Craft of Scientific Writing*, 4th ed., Springer, 2018
  (Lessons 1–10, Appendices A–D).
- E. R. Tufte, *The Visual Display of Quantitative Information* (2nd ed.,
  Graphics Press, 2001) and *Beautiful Evidence* (Graphics Press, 2006):
  data-ink ratio, direct labeling, small multiples, and high-density technical
  briefs.
- M. Alley, H. Hobrom, and S. Sijwali, "Three Stylistic Weaknesses of AI
  Writing in Engineering Documents and Prompts to Address Those Weaknesses,"
  extended abstract, 2026 ASEE St. Lawrence Regional Conference, Ithaca, NY,
  25 April 2026, summarized at
  <https://www.craftscicom.org/chatgpt_style_summaries.html>. The §4 figures
  come from this study.
- craftscicom.org: Writing; Emails and Letters; Professional Email Format;
  Professional Letter Format; Reports; Sample Report Format; Design Reports;
  Laboratory Reports; Research Papers; Grammar Refresher, Grammar,
  Punctuation, Usage, Grammar Glossary; AI Writing; Strong Examples of AI
  Writing; Writing Styles of AI; Writing Style of Claude; Writing Style of
  ChatGPT; Faculty Quotations: AI Writing.
- M. Alley, sentence-variety handout; model design report (Penn State
  ME 340); Penn State engineering writing workbooks (sample abstract,
  laboratory reports, documentation).
- G. M. Whitesides, "Whitesides' Group: Writing a Paper", *Advanced
  Materials* 16(15), 2004.
- Argonne National Laboratory, *Communicating Science* ("Mapping Out Your
  Science Report" and "Guide to Formatting Research Reports").
- MIT Communication Lab (NSE, ChemE, CEE, MechE CommKits) and MIT NSE
  22.THT (*Undergraduate Thesis Tutorial*, OCW).
- K. M. Hanson (LANL, ret.), "Writing for Publication" workshop slides.
- Nature Portfolio, editorial policy on artificial intelligence.

The case studies and the failure table in §9 draw on these sources. Full links
and the caveats are in [references/ai-research-workflow.md](references/ai-research-workflow.md).

- A. Gupta, "Effective and cautious use of AI for research," 2026, and the
  associated preprint on AI-assisted analytical theory.
- M. D. Schwartz, "Vibe physics: The AI grad student," 2026.
- M. Zimmer, N. Pelleriti, C. Roux, and S. Pokutta, "The Agentic Researcher,"
  2026.
- T. Tao, "On writing," and "Terence Tao on AI in mathematics (and beyond),"
  2026. The latter is a curated summary drafted with AI and reviewed by Tao.
- H. Cohn, "The technical debt of AI-generated mathematics," 2026, and
  "Advice for amateur mathematicians on writing and publishing papers."
- R. Webb, "How AI does, and does not, change the way I do math," 2026.
- D. Koukoulopoulos, "A CERN for AI-assisted science?" 2026.
