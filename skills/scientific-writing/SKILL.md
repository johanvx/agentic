---
name: scientific-writing
description: Draft, revise and proofread scientific and engineering documents in Michael Alley's style (precise, clear, connected sentences; informative summaries; organization readers expect) - emails, letters, memo and design reports, laboratory reports, research papers - in English, French and Chinese, with LaTeX or Word for submission and Typst (sci-propos-writing) for drafting. Use also for AI-assisted paper projects (project layout, evidence ledger, synthesis, review, next steps), grammar, punctuation and usage questions, AI-use statements, and reviews of a draft returned in its own file format.
compatibility: LaTeX; Word templates and python-docx (via uv) for .docx; Typst 0.15 with the sci-propos-writing package for drafting and preview; poppler (pdftoppm) and LibreOffice to render and check pages; Python (uv) for analysis scripts. Emails need nothing.
---

# Scientific writing

This skill helps engineers and scientists write documents that readers can
use: emails, letters, memo and design reports, laboratory reports and
research papers. It follows Michael Alley's *The Craft of Scientific
Writing* (4th ed., Springer, 2018) and his website craftscicom.org. Every
writing decision there concerns **content**, **style** (how the content
reaches the reader) or **form** (grammar, punctuation, usage, format). We
assume the content belongs to the author; this skill works on style and
form, and on organization.

| Output | Where |
|---|---|
| Email, short message | In the conversation, plain text ready to paste (§6.1) |
| Letter, memo, internal report | LaTeX (§9.1), Word (§9.2), or Typst (§9.3) |
| Journal or conference paper | LaTeX with the venue class (§9.1) or Word with the venue template (§9.2). Typst is for drafting only (§9.5). |
| A paper or report with code, data and figures over several sessions | The AI-assisted research workflow (§12), with templates in [assets/research-project/](assets/research-project/README.md) |
| A review of someone's draft | In the draft's own format: Word comments, a marked Typst or LaTeX file, suggestions in Google Docs (§10) |

## 1. Find the tools first

For LaTeX, use the project's class, bibliography style, and build command. The
Word templates and the Typst package live in the **`sci-propos`** repository; the
Typst package isn't on Typst Universe yet.

1. **LaTeX.** Use the project's class (or the journal's template), bibliography
   style, and build command. Keep the existing preamble, macros, labels, and
   citation keys. Do not convert an existing `.tex` project to another format. If
   the project has no class, use a standard article or report class.
2. **Word.** If the project already has a `.docx`, use it and keep its styles.
   Otherwise, use `word/sci-propos-report.dotx` (A4) or
   `sci-propos-report-us-letter.dotx` in the checkout.
3. **Typst.** Use Typst for drafting and preview. Before submission, port the
   approved draft to the venue's LaTeX class or Word template (§9.5). Do not
   submit a Typst manuscript unless the venue accepts it. Compile a two-line file:
   `#import "@preview/sci-propos-writing:0.1.0": *` then `#show: report`.
   If the package is missing, look for a `sci-propos` checkout in the user's
   folders; its README says how to copy `core/` and `writing/` into Typst's
   local package folder (macOS `~/Library/Application Support/typst/packages/preview/<name>/0.1.0/`,
   Linux `~/.local/share/typst/packages/preview/<name>/0.1.0/`, Windows
   `%APPDATA%\typst\packages\preview\<name>\0.1.0\`). Ask before copying
   into system folders.
4. **Nothing found?** Ask for the repository, or build from the rules in
   this file and say so.

Work files go in the project's `tmp/` folder. For Python steps use `uv`
(`uv run --with python-docx python …`); if `uv` is missing, stop and ask.

## 2. Before writing: audience, purpose, occasion

Settle these first; ask only for what the request and files don't say.

- **Audience:** who reads, what they already know about the work, and how
  they will read (on a phone, skimming, forwarding, filing).
- **Purpose:** inform, request, persuade, instruct, record. How much
  persuasion does the reader expect?
- **Occasion:** length, formality, format, deadline, politics. A course or
  journal format wins over this skill's defaults.
- **Language:** English, French, Simplified or Traditional Chinese. The journal-paper
  workflow (§12) covers English and Chinese. The conventions of §6–§8 change with
  the language.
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
paper project, use §12.

## 4. How this skill writes (and checks its own text)

Alley's group measured AI summaries against human ones: AI sentences were
longer (22 against 20 words), their words longer (6.1 against 4.9
letters), and 85 % of them opened with the subject. So everything this
skill writes, and every revision it proposes, meets these targets:

1. **Mean sentence length under 20 words**, with real variety: some of 10
   words, some of 25.
2. **Short, plain words.** Prefer verbs to abstract nouns: "identify", not
   "identification"; "portable", not "portability".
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
uv run python - <<'EOF'
import re, statistics as st
t = open("tmp/text.txt", encoding="utf-8").read()
s = [x for x in re.split(r"(?<=[.!?])\s+", t) if len(x.split()) > 2]
w = re.findall(r"[A-Za-z]+", t)
print("sentences", len(s), "mean words", round(st.mean(len(x.split()) for x in s), 1))
print("letters per word", round(st.mean(len(x) for x in w), 2))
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

### 5.2 Ambiguity

- Never let **"this"** stand alone: write "this result", "this method".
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

### 5.4 Begin with the familiar

Each first sentence orients the reader and also takes a step forward.
Define unavoidable unfamiliar terms. Map long sections. Anchor
illustrations in something the reader knows.

### 5.5 Connecting ideas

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

### 5.6 Organization

- **Title:** specifies the scope: the field first, then what separates the
  work from others. Keep the small words that show relations. Name special
  document types ("progress report"). A sentence title suits some fields
  when the work has one takeaway.
- **Introduction:** what the work is (scope and limitations), why it
  matters (show it: for curiosity-driven work, raise the question), the
  background needed (in research, a literature review that credits others
  and shows the gap), and a map of the document.
- **Middle:** logical and persuasive; stages in groups of two to four;
  parallel headings; never a lone subsection; paragraphs mostly 7–11
  lines, none over 15; each paragraph opens with its point.
- **Conclusion:** summarises the middle and looks ahead; no new evidence.
  It reaches a plateau, not a peak.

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

### 5.8 Illustrations and equations

- Refer to every figure and table in the text before it appears, and say
  what to notice.
- Captions: an identifying phrase, then one or two sentences on the key
  details. Figure captions below, table titles above.
- Equations belong to the sentence: punctuate around them and define
  every symbol after them ("where *h* is …").

## 6. Document types

### 6.1 Emails

First ask whether email is the right medium. Then:

- **Subject line:** the topic and its perspective, from the reader's side
  ("Request: two days of wind-tunnel time in March for the cylinder
  tests"), not a one-word label.
- **Beginning:** the purpose in the first paragraph, ideally the first
  sentence ("Please consider me for …", "Could you …").
- **Middle:** one paragraph per supporting point; facts the reader needs.
- **Ending:** the next step: what you want the reader to do, or what you
  will do ("With your approval, I will book the tunnel on Monday.").
- **Length and form:** fits one screen; sentences averaging under 20
  words; paragraphs under 7 lines; single spacing, a blank line between
  paragraphs, no indents. Copy (cc) anyone named or directly affected.
- **Tone:** balance *I* and *you*; respect titles (Dr., Professor); never
  "Hey"; watch exclamation marks.

Conventions by language:

| | Salutation | Closing | Notes |
|---|---|---|---|
| English (US) | "Dear Dr. Lee:" (business), "Dear Dr. Lee," (less formal) | "Sincerely," / "Best regards," | Colon after a formal salutation |
| French | « Madame, » / « Monsieur, » / « Madame, Monsieur, »; « Bonjour Madame Martin, » for routine emails | « Cordialement, » (email); formal letters end with a formule de politesse | Space before : ; ? ! |
| Simplified Chinese | 尊敬的王教授：/ 王老师：+ 您好！ | 此致 / 敬礼！, or 祝好！; then name and date | Full-width punctuation；正文首行可不缩进 in email |
| Traditional Chinese | 王教授您好：/ 王教授鈞鑑：(formal) | 敬祝 / 研安 (to a professor), 順頌 / 時祺; 學生 王小明 敬上 | Full-width punctuation |

Deliver an email as plain text in the reply: Subject line, then the body.

### 6.2 Letters

Formal letters (cover letters, recommendations, formal requests). Get to
the point in the first sentence; one page if possible; sentences under 20
words on average; paragraphs under 7 lines; the last paragraph says what
you want the reader to do. Build them with `letter` (§9.3), which sets each
language's layout:

- **English**, modified block style: your address and the date on the
  right; the inside address on the left; "Dear …:"; indented paragraphs;
  "Sincerely," and your name aligned with the date; "Enclosure:", "cc:".
- **French:** expéditeur en haut à gauche, destinataire à droite, « Ville,
  le 7 novembre 2026 », « Objet : », « P. J. : », civilité, formule de
  politesse reprenant la civilité (« Je vous prie d'agréer, Madame,
  l'expression de mes salutations distinguées. »), signature à droite.
- **Chinese:** 称呼顶格；问候语「您好！」另起一行；正文首行缩进两字；结尾
  「此致」缩进两字、「敬礼！」另起一行顶格（繁體常用「敬祝」「研安」）；署名
  和日期在右下；附件在最后。

### 6.3 Memo reports and design reports

A memo heading (Date, To, From, Subject), then sections. The subject states
the document type and scope. Alley's model design report shows the moves:

1. **Introduction:** the problem and why it matters (with a sourced
   number); the client and the assignment; the customer defined precisely;
   a map of the report.
2. **Customer needs:** where they came from (interviews, site visits, the
   project description); primary and secondary needs; one paragraph per
   primary need, opening with a sentence that names it.
3. **Metrics and specifications:** a table linking each need to a metric,
   a target value, the source of the target, and the test with its pass
   criterion.
4. **Conclusion:** the needs restated, then the next phase.
5. **Appendices** (schedule, management plan) and numbered references.

Design reports at later stages follow the design process: customer needs,
concept generation, concept selection (show the reasoning step by step,
with a selection matrix), prototypes and tests, final design.

### 6.4 Laboratory reports

Follow the instructor's order if it differs. Usually:

1. **Title and summary (abstract):** an informative synopsis, about 200
   words, with numbers: set-up, method, findings, their meaning.
2. **Introduction:** the experiment, its objectives (the conclusions check
   them), why it matters, the background (often the theory).
3. **Procedures:** a first-person narrative of what was done, enough to
   repeat it. For standard procedures, only what could change the result;
   for new ones, more detail and the reason for each step.
4. **Results and discussion:** the heart of the report. Analyse; give
   implications; discuss errors (sources, size, effect on the conclusions);
   graphs for numbers. Combine results and discussion when one result is
   needed to understand the next.
5. **Conclusions:** each objective, and whether it was met; if not, why.
6. **Appendices:** full data and calibrations, each introduced.

### 6.5 Research papers

Whitesides' process, which Alley recommends:

- **Write from outlines** of data: figures with captions, tables,
  equations, section headings, little text. Iterate the outline with the
  co-authors before drafting prose.
- **Order by importance**, not chronology.
- **Introduction:** the first sentence states the objective and why it
  matters; then the background (who did what), the gap, the approach, and
  the expected conclusion.
- **Results and discussion**, usually combined, organized by topic, with
  **specific, information-rich subheadings, often full sentences** ("The
  rate of self-exchange decreases with the polarity of the solvent"), the
  headline of the assertion-evidence approach applied to a paper.
- **Conclusions** interpret at a higher level; they don't just summarize.
- **Write the abstract last.** Past tense for what was done, present tense
  for what remains true.
- Mind the journal: its format, word limits, reference style and AI policy
  override these defaults.

Tao adds: write a rapid prototype first, then revise. Use the introduction to sell
the key points accurately. Factor the paper into lemmas or sections, and choose
notation with care. Write in your own voice, with your past self as the audience.
Aim for a local maximum in the ratio of results to effort, and proofread before
submission.

Cohn's test for the introduction: explain what the paper is about and what it
relates to. Say why the reader should care and what techniques the paper uses.
Do not brag. Let the context make the case.

Define every symbol before first use. Keep a notation table in the methods or
appendix. Use standard notation unless a new symbol earns its place. Gupta's
experience: bad notation can spoil a good result.

For a project that runs over several sessions and rests on code or data, use the
research workflow in §12. It adds a project record, an evidence ledger, and
verification gates to the outline-of-data method.

### 6.6 Instructions and proposals

Instructions rely on numbered steps, one action per step, with the result
the user should see. A proposal is an argument for how to solve a problem:
the problem and its importance, the approach and why it will work, the
plan, the team, the cost.

## 7. Form: grammar, punctuation, usage

Use these names when flagging an error, so the author can look the rule up.

### 7.1 Grammar

- A **sentence** has a subject and a finite verb and makes a complete
  thought. A **fragment** lacks one of them.
- A **run-on** joins two independent clauses wrongly: a **comma splice**
  ("…, it is used …") or no punctuation at all. Four fixes: a period; a
  semicolon; a comma and a coordinating conjunction (and, but, or, nor, for,
  so, yet); or a subordinate clause ("Because …, …"), the most
  sophisticated. Adverbs such as *however* and *therefore* can't join
  clauses with a comma.
- **Misplaced or dangling modifiers**, often participial phrases at the
  start: "Using a wind tunnel, the number was measured" (the number didn't
  use it).
- **Parallelism:** items in a series, and in correlative pairs (both …
  and, not only … but also, either … or), share one grammatical form.
- Severity: errors that unsettle every reader (run-ons, fragments,
  dangling modifiers) come first; "rules" that only some readers enforce
  (split infinitives, a final preposition) last.

### 7.2 Punctuation

- **Period:** the strongest stop; challenge strings of short, stilted
  sentences.
- **Comma:** after introductory phrases and clauses; around parenthetical
  elements (both commas); before contrasting elements; the serial comma in
  series of three or more (US technical style; British and French usage
  often omit it: follow the document's style).
- **Colon:** the text before it must stand alone as a sentence; it
  introduces a list, a definition, an equation.
- **Semicolon:** joins closely linked independent clauses; separates items
  of a list that contain commas.
- **Dash:** stronger than a comma, sets off a phrase, often at the end;
  overuse breaks the flow.
- **Hyphen:** compound modifiers before a noun ("low-cost sensor", but
  "the sensor is low cost").
- **Quotation marks:** US style puts periods and commas inside. French uses
  « » with spaces inside; Chinese uses “ ” and 「 」 (Traditional).
- **French spacing:** a space before : ; ? ! and inside « » (narrow
  no-break spaces where the tool allows). **Chinese:** full-width
  punctuation (，。：；？！), no spaces around it.

### 7.3 Usage

- **Confused pairs:** affect/effect, amount/number, compose/comprise
  (the whole comprises the parts), continual/continuous, farther/further,
  fewer/less (fewer for countable things), its/it's, lead/led,
  principal/principle, that/which (restrictive *that*; *which* after a
  comma).
- **Misused words:** *hopefully* doesn't mean "it is hoped"; *plethora*
  means too many; *simplistic* means too simple.
- **Nonsense expressions:** center around → center on; irregardless →
  regardless; is comprised of → comprises or is composed of; peaked my
  interest → piqued.
- **Tense:** past for what was done ("we measured"), present for what
  remains true ("the correlation overpredicts").
- **Numbers:** numerals with units ("5 mm"), for values of 10 and more, and
  in series of values; words for small counts in running text ("three
  runs"); never start a sentence with a numeral. *Data* is plural.
- **Agreement and possessives:** the verb agrees with the subject, not the
  nearest noun.

### 7.4 Citing sources

- Cite others' ideas, measurements, computations, wording and images, and
  any controversial assertion. Common knowledge (widely known constants,
  dates) needs none; a specific measurement does.
- **Paraphrase** more than you quote. Quote only when the wording is
  unusual and nothing is more precise, when the speaker's authority
  matters, or when the exact words matter (law). Long quotations (three
  lines or more) are indented blocks without quotation marks.
- Alley's default style is **author–year in brackets**: "[Perry and
  Siebers, 1986]", or "Perry and Siebers [1986]" when the names are part of
  the sentence; three or more authors as "first author and others";
  references alphabetical at the end. Use the course's or journal's style
  instead when it has one (IEEE numbered is common in engineering; GB/T
  7714 in Chinese).

## 8. Format

- **Type:** serif body text for long documents (Noto Serif, or Cambria in
  Word), bold sans-serif titles, headings and labels (Noto Sans, Calibri);
  sans body text is fine for emails and on request. 11 pt Noto Serif (12 pt
  Times) single column; no all capitals; italics for terms and foreign
  words.
- **Headings:** in English, initial capitals (capitalize the first and last
  words and all others except articles, conjunctions and short
  prepositions); in French and Chinese, sentence style. Short reports may
  use the title as the only major heading; formal reports name sections.
- **Paragraphs:** English and French in block style with space between;
  Chinese with a two-character first-line indent.
- **Illustrations:** placed after the paragraph that first mentions them;
  figure captions below, table titles above; "Figure 1", "Table A-1" in
  appendices.
- **Abbreviations:** plurals and decades without apostrophes (CDs, 1970s).

## 9. Building documents

### 9.1 LaTeX

Use the project's class, bibliography style, and build command. Keep the existing
preamble, macros, labels, and citation keys. Do not convert an existing `.tex`
project to another format. For a journal, use its class and style files. For a
report, use `article` or `report` with the project's packages. Compile with the
project's command (`latexmk`, `pdflatex`, `xelatex`, or `lualatex`) and report
missing references, figures, and build errors. Edit the `.tex` file in place and
keep the diff small. If a LaTeX linter is available, use it.

### 9.2 Word

Start from `sci-propos-report.dotx`, or build with python-docx (through
`uv`) on a copy of it, using its styles: Normal, Title, Subtitle, Document
Kind, Byline, Summary Heading, Heading 1–3, Caption with Caption Label,
Three-Line Table, Bibliography, Code, Placeholder. Type heading numbers;
keep captions below figures and above tables. Use the `docx` skill when available
for tracked changes, comments, and complex layouts. For a
journal, use its Word template and keep its styles. To revise an existing
`.docx`, work on a copy and use its existing styles. Do not rebuild the document
from scratch.

### 9.3 Typst: `sci-propos-writing`

Typst is a drafting and preview format here. It is fast for equations, figures,
and layout. Do not submit a Typst manuscript unless the venue explicitly accepts
it. Port the approved draft to LaTeX or Word (§9.5).

```typst
#import "@preview/sci-propos-writing:0.1.0": *
#show: report.with(
  kind: [Laboratory report],
  title: [Heat Transfer from a Heated Cylinder in Cross-Flow],
  authors: ([#ph[Author one]], [#ph[Author two]]),
  affiliation: [#ph[Course] · #ph[University]],
  summary: [What was done, how, what was found (with numbers), and what it means.],
  lang: "en", style: "serif", paper: "a4",
)
= Introduction
...
#show: appendix
= Raw Data
...
#bibliography("refs.bib", style: "chicago-author-date")
```

- **`report`**: `kind`, `title`, `subtitle`, `authors`, `affiliation`,
  `date`, `summary`, `summary-title`, `keywords`, `toc`, `title-page`,
  `numbered`.
- **`memo`**: `to`, `from`, `cc`, `date`, `subject`, `kind`, `note`
  (footer), `numbered` (off).
- **`letter`**: `sender`, `recipient`, `date`, `place` (French), `subject`,
  `salutation`, `closing` (`auto` per language; two lines in Chinese),
  `signature`, `signature-image`, `enclosures`, `cc`.
- **`paper`**: `title`, `authors` (with `inst(1)`), `affiliations`,
  `correspondence`, `date`, `abstract`, `keywords`.
- **Common options:** `lang` (`en`, `fr`, `zh-Hans`, `zh-Hant`), `style`
  (`serif` default, `sans`), `paper` (`a4`, `us-letter`), `size` (11 pt),
  `justify` (English ragged, French and Chinese justified), `primary` (the
  accent color of placeholders and links; green by default), font
  overrides.
- **`#show: appendix`** starts appendices: each on a new page as "Appendix
  A: Title", figures A-1. Figures and tables are referenced with labels
  (`@fig:nu` gives "Figure 1"); tables get the three-line style.
- `typst init @preview/sci-propos-writing:0.1.0 my-report` starts from a
  report template whose comments list what each section needs. The
  package's `gallery/` has a letter, memo report, lab report and paper in
  each language.
- Fonts: pass `--input fonts="$(typst fonts | paste -sd, -)"` to avoid
  warnings; Noto fonts must be installed.

### 9.4 Other formats

Markdown or Google Docs: apply the same rules with the document's own tools. Edit
a file the user gave in its own format; don't convert it.

### 9.5 From draft to submission

Typst is a drafting format. LaTeX and Word are the submission formats unless the
venue says otherwise. Before submission:

1. Ask for the venue's LaTeX class or Word template, bibliography style, and
   submission checklist. Record them in `SUBMISSION.md`. Do not invent a template.
2. Freeze the content: claims, numbers, equations, figure captions, labels,
   citations, author order.
3. Port the approved draft into the venue template. Do not trust a lossy
   conversion. Rebuild the structure in the template and preserve the content.
4. Build and render every page. Compare the final PDF with the approved draft:
   equations, figures, tables, references, page limits, anonymization, required
   statements.
5. Report differences and unresolved template gaps. Do not submit.

## 10. Proofreading and reviewing

1. **Ask what kind of review** if unclear: a light proofread, a style
   edit, or a full review. Respect the author's voice; never rewrite
   silently.
2. **Read in passes:** content and organization (title, summary,
   introduction, headings, conclusion, illustrations), then style (§5),
   then form in the order grammar → punctuation → usage (§7), then format
   (§8). Report the most serious problems first.
3. **Name the rule in every comment**, in brackets, then one sentence of
   explanation and a suggested fix:
   "Run-on (comma splice) [grammar]: two independent clauses joined by a
   comma. Suggest: '…applications: engineers use it to design heat
   exchangers.'"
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
   - **Pasted text:** a list of findings in the reply, then a corrected
     version only if asked.
5. **Check your own suggestions** against §4: they must be shorter and
   plainer, not longer.
6. **Summarize** the review in a few lines: the main patterns (for
   example, "subject openers in 80 % of sentences; three comma splices")
   and what to fix first.

The repository's `examples/proofreading/` shows a laboratory-report draft
returned with twelve such comments.

### 10.1 Auditing an AI-assisted draft

AI-assisted drafts fail in characteristic ways. Check these before a style pass:

- **Trace every number and claim** to `evidence/claims.csv` and the check that
  supports it. A number without a path is a defect.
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
- **Compare thresholds, seeds, normalization, and baselines** with `CHECKS.md`
  and `RESEARCH.md`.
- **Find zombie sections**, repeated paragraphs, and notation that drifted.
- **Compare the abstract, results, and conclusion.** They must report the same
  numbers and scope.
- **Ask for a line-by-line check** and repeat it. A model that says "verified"
  has not necessarily checked.
- **Ask an independent reader.** AI review does not replace a coauthor or a
  referee.

If the draft is Typst and the venue requires LaTeX or Word, add a porting-risk
check: equations, figures, references, page limits, and anonymization (§9.5).

The full failure table is in
[references/ai-research-workflow.md](references/ai-research-workflow.md) §10. The
red-team prompts are in §11 and §13.

## 11. Workflow and checks

For a paper with code, data, and multiple sessions, run the research loop in §12
before the document workflow below.

1. Settle audience, purpose and occasion (§2), and the format.
2. Outline before prose for anything longer than a page; for papers, an
   outline of the data (§6.5).
3. Draft, or revise the author's draft; write summaries and abstracts last.
4. If the draft is Typst and the venue requires LaTeX or Word, port it into the
   venue template (§9.5) before the build.
5. Build; render every page to PNG (`pdftoppm -r 60 -png doc.pdf tmp/p`;
   for Word, convert a copy with `soffice --headless --convert-to pdf`) and
   look at each one. If you can't view images, ask the user to check.
6. Check, before delivering:
   - the title specifies the scope; the summary is informative, with
     numbers, and stands alone;
   - the first sentence of each section orients and takes a step; the
     conclusion adds no new evidence;
   - every figure and table is mentioned before it appears, with captions
     in the right place;
   - every number has a unit and a source; every citation is verified; no
     invented content; placeholders are marked;
   - sentences average under 20 words; openers vary; no standalone "this";
     no comma splices or dangling modifiers;
   - the format and language conventions of §6–§8, or the course's or
     journal's own;
   - an AI-use statement where one is expected.

## 12. AI-assisted research projects

Use this section for a paper or report that runs over days or weeks and rests on
code, data, figures, and claims. For an email, a letter, or a one-page memo, skip
it. The full workflow, evidence formats, review audit, prompts, and sources are in
[references/ai-research-workflow.md](references/ai-research-workflow.md). Copy the
templates from [assets/research-project/](assets/research-project/README.md). A
worked paper project is in [references/worked-examples.md](references/worked-examples.md).
Pi prompt templates wrap the main steps: `/paper-project`, `/paper-resume`,
`/paper-checks`, `/paper-synthesize`, `/paper-draft`, `/paper-review`,
`/paper-finalize`, `/paper-next`, `/paper-bilingual`, and `/paper-report`.

### 12.1 What the documented cases show

The three documented projects share a pattern: small tasks, a persistent record,
checks fixed in advance, independent verification, and a human who owns the
decisions.

The failures are as instructive as the pattern. Gupta's AI output was often
unreadable. In the electrophoresis case, the model defended a wrong coefficient,
proposed a 0.8 fudge factor, and produced two sign errors that cancelled. Schwartz's
AI skipped tasks, tuned parameters to match plots, and dropped an uncertainty
component. Three models agreed and still missed terms.

The Agentic Researcher team found that a report and a TODO list matter as much as
the model.

Tao adds the test: use AI only where you can red-team the output. Cohn warns that
AI can produce plausible slop. Webb reminds us that understanding and interest are
the contribution. These are case studies and expert advice, not controlled trials.
Treat the speed-ups as author-reported.

### 12.2 The project record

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

Map the existing project first. Do not move old files to fit the template. A small
project can keep only `RESEARCH.md`, `STATE.md`, and `evidence/claims.csv`. For a
theoretical or review paper, keep `sources/`, `evidence/claims.csv`, `STATE.md`,
and `manuscript/`. Skip `data/`, `runs/`, and `analysis/`. Add `SUBMISSION.md`
and `submission/` when the venue format and template are known.

### 12.3 The session loop

1. **Startup.** Read `RESEARCH.md`, `STATE.md`, `TASKS.md`, and `CHECKS.md`. Read
   the recent runs and `CORRECTIONS.md`. Summarize the best verified result, the
   last experiment, and the next task. Do not read every old transcript.
2. **Plan.** Choose one task card. Restate the question, the one variable, the
   acceptance check, the budget, and the stop condition.
3. **Execute.** Make the smallest change that answers the question. Record the
   command, environment, seed, input checksum, code revision, and any uncommitted
   patch.
4. **Verify.** Run the pre-registered check. Add a negative control or a limit
   when possible. Grade the claim `verified`, `partially verified`, or
   `unverified`.
5. **Record.** Update `STATE.md`, `CORRECTIONS.md`, and `evidence/claims.csv`.
   A result that is only in the chat is not recorded.
6. **Close.** Write the next task and the stop condition. The next session should
   resume from `STATE.md` without reading the whole conversation.

### 12.4 Evidence rules

`evidence/claims.csv` is the bridge between the research record and the paper.
Use one row per claim. Record the scope, the run IDs, the input hash, and the
code revision. Add the analysis path, the check ID, the source locator, the
figure or table, and the manuscript location.

Claim states: `proposed`, `supported`, `rejected`, `unresolved`. Only `supported`
claims may appear in the results or the conclusion. Every sentence in the results
should trace back through:

```text
raw data -> analysis -> figure or table -> claim -> sentence
```

Non-negotiables:

- Do not fit a parameter without asking.
- Do not shrink an uncertainty or delete an error component.
- Do not change a threshold, seed, normalization, or baseline without recording
  why.
- Do not delete a failed run.
- Do not fabricate a citation, number, or result.
- Do not skip a derivation step. Show it or say you do not know.
- If a known limit fails, say so. Do not steer the derivation or add a fudge
  factor.
- State uncertainty plainly.
- Do not present an unverified claim as a finding.

### 12.5 Synthesis and drafting

Before drafting, build a **source matrix** for the introduction and a **result
matrix** for the results. Then write a one-page research brief: question, gap,
approach, three to five results with numbers and uncertainty, scope, limitations,
and the next decisive test.

Outline the data before the prose: figures, tables, equations, and headings.
Draft results from supported claims only. Write the abstract last.

For English and Chinese papers, keep one claim ledger and make both abstracts
report the same numbers, scope, and uncertainty. Define terms once per language.
Translate the claim, not the confidence. If you have `ste-writing`, use it for
sentence-level control.

### 12.6 Review gate

Review in passes: evidence, structure, paragraphs, sentences, form, and policy.
Use the AI slop audit in §10.1. It covers fabricated citations, invented terms,
unsupported steps, parameter tuning, dropped uncertainty, moved thresholds,
zombie sections, inconsistent notation, overclaim, and lost voice. If the venue
requires LaTeX or Word and the draft is Typst, port it with §9.5 before the final
review. Report blocking, major, and minor findings. Ask an independent reader. AI
review does not replace peer review.

### 12.7 Next steps and further ideas

Close every session by updating `STATE.md`. Record verified results and paths,
unresolved questions, and failed results. Add the next task, its acceptance check,
the stop condition, and the decisions the researcher must make.

For each next step, write:

- the question, the evidence needed, and the cheapest decisive test;
- the cost, the risk, and the decision.

To generate ideas, ask for adjacent methods, failed assumptions, contradictions,
and a cheap distinguishing test. Then review each idea with:

- the claim, the mechanism, and the novelty;
- the prior art, the evidence, and the falsification;
- the feasibility, the interest, the risk, and the verdict.

Webb's test is the one to apply before writing: what is the interesting claim? A
bad idea costs more time than it saves. Use three horizons: now (one or two weeks),
next (one to three months), and later (speculative).

### 12.8 Limits

The cases are self-reported. AI can fabricate citations, terms, numbers, and
verification. A context window is not memory. Verification, context management,
and cost remain open problems.

AI is strongest on well-defined tasks with an expert who can check the work. It
is weakest on open-ended problems that need taste and judgment. The authors remain
responsible for the paper, the data, the code, and the disclosure.

The goal is insight, not a formula. If you cannot explain the result without the
tool, you have not finished.

## Related skills

If you have `scientific-presentation` and `scientific-poster`, use them for talks
and posters on the same work. Both follow the same assertion-evidence rules and
share the sci-propos style.

`docx` handles complex Word edits, tracked changes, and comments. Use it for a
`.docx` that needs more than a text edit.

`ste-writing` applies ASD-STE100 sentence limits and a checker to the same prose.
Use it after the evidence and structure are in place, not as a substitute for them.
If the `output-discipline` extension is loaded, `/discipline check` runs that
checker on the last reply.

## Sources

The text paraphrases the sources. It reproduces no text or templates from them.

- M. Alley, *The Craft of Scientific Writing*, 4th ed., Springer, 2018
  (Lessons 1–10, Appendices A–D).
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
- Nature Portfolio, editorial policy on artificial intelligence.

The AI-assisted research workflow in §12 draws on these sources. Full links and
the caveats are in [references/ai-research-workflow.md](references/ai-research-workflow.md).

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
