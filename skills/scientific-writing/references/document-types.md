# Document Types

Read this reference when drafting or structuring a specific scientific or engineering document: emails, formal letters, memo or design reports, laboratory reports, research papers, instructions, or proposals. Scientific manuscripts default to English, whereas user-requested deliverable languages (including Simplified Chinese `zh-Hans` built-in locales or other languages) are honored throughout.

## Emails

First confirm that email is the right medium. Deliver emails as plain text ready to paste (Subject line, then body) fitting one screen where practical:

- **Subject line:** state the topic and reader action clearly (for example, `Request: two days of wind-tunnel time in March for cylinder tests`), not a one-word label.
- **Opening:** state the core request or update in the first paragraph, ideally the first sentence.
- **Middle:** use one short paragraph per supporting point containing only the facts the reader needs.
- **Ending:** state the concrete next step and timeline (what you ask the reader to do or what you will do next).
- **Length and tone:** keep sentences under 20 words on average, paragraphs under 7 lines, single spacing with blank lines between paragraphs, and no indents. Balance *I* and *you*, respect titles (`Dr.`, `Professor`), avoid casual greetings such as `Hey`, copy (`cc`) anyone named or directly affected, and reserve exclamation marks for rare informal notes.

Language conventions (`en` and `zh-Hans` are built into `sci-propos`, whereas languages such as French or Traditional Chinese follow general conventions outside built-in locales):

| Deliverable language | Salutation convention | Closing convention | Formatting notes |
|---|---|---|---|
| **English (`en`)** | Formal colon (`Dear Dr. Lee:`); routine comma (`Dear Dr. Lee,`) | `Sincerely,` or `Best regards,` | Flush-left unindented paragraphs with blank lines between them |
| **Simplified Chinese (`zh-Hans`)** | Honorific title plus surname and full-width colon, followed by a brief greeting line | Standard formal closing split across lines (or brief warm closing), followed by name and date | Full-width Chinese punctuation without surrounding spaces; no first-line indent required in email body |
| **Other languages (outside `sci-propos` locales)** | Match target-language formal honorifics and punctuation (for example, French formal salutation with comma) | Match target-language formal closing conventions | Apply general clarity and brevity rules while following local orthographic norms |

## Formal Letters

Use formal letters for journal cover letters, formal requests, and recommendations. State the purpose in the first sentence, fit one page when possible, keep sentences under 20 words on average and paragraphs under 7 lines, and close with the requested action. Build letters with `letter` in `sci-propos-writing:0.2.0` ([building-documents.md](building-documents.md)), which supports both `en` and `zh-Hans`:

- **English (`en`), modern flush-left block style:** sender block top left (optional logo top right), date flush left, recipient address, optional bold subject line, formal salutation (`Dear Editor:` or `Dear Dr. Lastname:`), justified unindented paragraphs, flush-left complimentary close (`Sincerely,`), signature, and optional `Enclosure:` or `cc:` lines.
- **Simplified Chinese (`zh-Hans`):** optional logo top left, centered bold subject line when provided, flush-left salutation, two-character first-line paragraph indent, standard two-line formal closing (closing lead-in on its own paragraph, followed by the flush-left salutation line), lower-right signature, date, and sender block, and attachments/copies at the bottom.

## Memo Reports and Design Reports

Choose a high-density brief for rapid engineering decisions and a structured design report for multi-stage projects.

- **Memo brief (`memo`, Tufte-inspired):** place a compact metadata header (`To`, `From`, `cc`, `Date`, `Subject`, optional `doc-id` and `logo` over a thin rule) at the top, followed immediately by the conclusion, key table or small-multiple figure, and concise rationale.
- **Formal design report (Alley's model moves):**
  1. **Introduction:** state the problem and why it matters (with a sourced number), identify the client and assignment, define the customer precisely, and provide a document map.
  2. **Customer needs:** explain how needs were gathered (interviews, site visits, project brief), distinguish primary from secondary needs, and write one paragraph per primary need opening with a sentence naming it.
  3. **Metrics and specifications:** build a table linking each need to a metric, target value, target source, and verification test with pass criteria.
  4. **Conclusion:** restate key needs and define the next project phase.
  5. **Appendices and references:** place schedules and management plans in appendices and use numbered references.

Design reports at later phases follow the engineering design sequence: customer needs, concept generation, concept selection (with step-by-step reasoning and a selection matrix), prototypes and tests, and final design.

## Laboratory Reports

Follow course or institutional instructions whenever they specify a different order. Standard sequence:

1. **Title and abstract:** write an informative synopsis (roughly 200 words) stating setup, method, quantitative findings, and meaning.
2. **Introduction:** state the experiment, explicit objectives checked later in Conclusions, motivation, and theoretical background.
3. **Procedures:** document what was executed clearly enough for independent repetition; for standard protocols note only what could change results, whereas for new procedures explain each step and why it mattered.
4. **Results and discussion:** summarize data with task-matched graphs or compact tables, analyze physical or numerical implications, quantify error sources and magnitudes, and state how uncertainties affect conclusions. Combine Results and Discussion when one finding is required to interpret the next.
5. **Conclusions:** evaluate every stated objective directly and explain unmet criteria honestly.
6. **Appendices:** house full calibration data, logs, or derivations, referencing each appendix in the main text.

## Research Papers

Combine Whitesides' outline-of-data method with six-level writing decisions ([writing-decisions.md](writing-decisions.md)) and venue-first compliance:

- **Outline from evidence first:** assemble figures with takeaway captions, tables, equations, and full-phrase headings before drafting prose. Start figure-outlining near 80% data readiness (do not wait for 100%) so gaps surface early, and match claim generality to verified evidence. Iterate a 2–3 page outline with co-authors or advisors using full-phrase entries (never 1–2 word topical placeholders or *"results will be discussed"*), readiness tags (`[Done]`, `[Running]`, `[Planned]`), and explicit statements of what pending runs test and what changes if they fail.
- **Order by importance, not chronology:** organize sections and findings by scientific significance rather than lab timeline.
- **Introduction (Cohn's test):** explain what the paper addresses and what it relates to, why readers should care, what gap remains across synthesized prior work, what techniques the paper uses, and what it contributes. Let concrete context make the case rather than bragging.
- **Rapid prototype and careful notation (Tao and Gupta):** write a focused prototype draft and revise deliberately; factor complex arguments into clear sections or lemmas; define every symbol before first use; keep a notation table in Methods or an appendix; prefer standard notation unless a new symbol earns its place.
- **Results and Discussion:** keep measurements separate from interpretation unless the venue combines both sections; use information-rich subheadings (crisp topical headings or concise finding sentences depending on field convention).
- **Abstract and Conclusion:** write the informative, quantitative Abstract last (past tense for completed work, present tense for enduring findings). Ensure Conclusions synthesize implications and limitations at a higher level without adding new data or citations.
- **Venue precedence:** target-journal instructions for section order, word limits, citation style, and AI disclosure override generic defaults.

For a multi-session project backed by code and data, use the `paper` skill for a complete ANE/PNE reactor-physics manuscript pipeline, or load [ai-research-workflow.md](ai-research-workflow.md) and `assets/research-project/` for a general research record with a claim ledger and verification gates.

## Instructions and Proposals

- **Instructions:** use numbered steps with one clear action per step and state the observable result readers should verify after critical actions.
- **Proposals:** build a structured argument moving through the problem and its importance, proposed approach and technical justification, execution plan with milestones, team qualifications, and resource or cost requirements.
