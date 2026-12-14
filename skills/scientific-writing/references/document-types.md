# Document Types

Read this reference when drafting or structuring a specific document type: emails, formal letters, memo/design reports, laboratory reports, research papers, instructions, or proposals.

## Emails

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

Conventions by language (`en` and `zh-Hans` are built into `sci-propos`; other
languages such as French or Traditional Chinese follow general conventions only
and are outside `sci-propos`'s built-in locales):

| | Salutation | Closing | Notes |
|---|---|---|---|
| English | "Dear Dr. Lee:" (formal), "Dear Dr. Lee," (routine) | "Sincerely," / "Best regards," | Colon after a formal salutation |
| Simplified Chinese | 尊敬的王教授：/ 王老师：+ 您好！ | 此致 / 敬礼！, or 祝好！; then name and date | Full-width punctuation；正文首行可不缩进 in email |
| Other (e.g., French / Traditional Chinese; non-built-in) | French: « Madame, » / « Bonjour Madame Martin, »; Trad. Chinese: 王教授您好： | French: « Cordialement, »; Trad. Chinese: 敬祝 / 研安 | Not built into `sci-propos` locales |

Deliver an email as plain text in the reply: Subject line, then the body.

## Letters

Formal letters (journal cover letters, recommendations, formal requests). Get
to the point in the first sentence; one page if possible; sentences under 20
words on average; paragraphs under 7 lines; the last paragraph says what you
want the reader to do. Build them with `letter` in `sci-propos-writing:0.2.0`
([building-documents.md](building-documents.md)), which supports `en` and
`zh-Hans`:

- **English (`en`), modern flush-left block style** (standard for journal cover
  letters and formal correspondence): sender block top left (optional logo top
  right), date flush left, recipient address, optional bold subject line,
  salutation ("Dear Editor:" / "Dear Dr. …:"), justified unindented paragraphs,
  flush-left closing ("Sincerely,") and signature, optional "Enclosure:" and
  "cc:".
- **Simplified Chinese (`zh-Hans`):** optional logo top left; centered bold
  subject line when provided; 称呼顶格；正文首行缩进两字；结尾「此致」另起一段、
  「敬礼！」顶格另起一行；署名、日期及发件人信息在右下；附件与抄送在最后。

## Memo reports and design reports

For rapid technical decisions, follow a **high-density engineering brief**
(`memo`, Tufte-inspired): a compact metadata header (`To`, `From`, `cc`,
`Date`, `Subject`, optional `doc-id` and `logo` over a thin rule), followed
immediately by the conclusion, key table or small-multiple figure, and concise
rationale.

For formal design reports, Alley's model design report shows the moves:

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

## Laboratory reports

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

## Research papers

Whitesides' process, which Alley recommends:

- **Write from outlines** of data: figures with captions, tables,
  equations, section headings, little text. Start figure-outlining around
  80 % data (never wait for 100 %) so gaps surface early, and match claim
  generality to the evidence you actually have. Iterate a 2–3 page outline
  with co-authors or an advisor before drafting prose: use full-phrase
  entries and 1-sentence figure/table takeaways (never 1–2 word topical
  headings or "results will be discussed"), tag sections with readiness
  status (`[Done]` / `[Running]` / `[Planned]`), and state what pending
  runs are expected to show and what changes if they fail.
- **Order by importance**, not chronology.
- **Introduction:** the first sentence states the objective and why it
  matters; then the background (who did what), the gap, the approach, and
  the expected conclusion.
- **Results and discussion**, usually combined, organized by topic, with
  **specific, information-rich subheadings** — either crisp topical headings
  ("Spatial Convergence and Runtime") or concise finding sentences ("Self-exchange
  rate decreases with solvent polarity") depending on field convention.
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
`paper` skill for a journal manuscript, and [SKILL.md](../SKILL.md) §9 for a smaller record. Both add a
claim ledger and verification gates to the outline-of-data method.

## Instructions and proposals

Instructions rely on numbered steps, one action per step, with the result
the user should see. A proposal is an argument for how to solve a problem:
the problem and its importance, the approach and why it will work, the
plan, the team, the cost.
