# Form (Grammar, Punctuation, Usage, Citations) and Zero-Chrome Format

Read this reference when resolving grammar, punctuation, scientific usage, citation style, or visual layout conventions. Use exact rule names when explaining mechanical choices so authors can verify edits quickly. English (`en`) and Simplified Chinese (`zh-Hans`) are built into `sci-propos`; general conventions apply to other languages outside built-in locales.

## Grammar

Fix high-severity structural faults before minor stylistic preferences because structural defects disrupt specialist comprehension immediately.

- **Sentence versus fragment:** every sentence requires a subject and a finite verb expressing a complete thought. Integrate standalone participial or noun fragments into full clauses.
- **Run-ons and comma splices:** never join two independent clauses with a bare comma (`..., it is used...`) or a conjunctive adverb (`however`, `therefore`) plus a comma. Repair with a period, a semicolon, a comma plus a coordinating conjunction (`and`, `but`, `or`, `nor`, `for`, `so`, `yet`), or subordination (`because`, `although`, `whereas`).
- **Misplaced or dangling modifiers:** ensure opening `-ing` or `-ed` participial phrases describe the grammatical subject of the main clause (`Using a wind tunnel, we measured the drag`, not `Using a wind tunnel, the drag was measured`).
- **Parallelism:** keep items in series, headings, bullet lists, and correlative pairs (`both ... and`, `not only ... but also`, `either ... or`) in matching grammatical forms.
- **Subject–verb agreement:** match the finite verb to the true head noun rather than a nearer prepositional noun, and treat `data` as plural (`the data show`, `these data were`) in formal STEM prose.
- **Severity order:** repair run-ons, fragments, and dangling modifiers first; treat contested usage preferences (split infinitives, clause-final prepositions) last.

## Punctuation

- **Period:** the strongest stop; challenge monotonous strings of choppy simple sentences when logical links call for coordination or subordination.
- **Comma:** place a comma after introductory phrases and clauses, on both sides of non-restrictive parentheticals, and before contrasting elements. Keep serial-comma usage consistent with venue style, noting that US technical style includes it whereas British and French conventions often omit it.
- **Colon:** precede a colon with a complete independent clause when introducing a list, definition, or displayed equation.
- **Semicolon:** join closely linked independent clauses or separate list items containing internal commas. Avoid packing 3+ parallel items into an inline semicolon chain when a bullet list is clearer.
- **Parentheses:** allow at most one brief parenthetical per sentence and avoid semicolons inside parentheses.
- **Dash:** stronger than a comma for setting off an aside; overuse breaks narrative flow.
- **Hyphen:** hyphenate compound modifiers before a noun (`low-cost sensor`, `high-precision ranging`), and leave them unhyphenated in predicate position (`the sensor is low cost`).
- **Quotation marks and spacing by language:** US English places periods and commas inside closing quotation marks (scientific prose permits logical punctuation when literal tokens matter). Simplified Chinese uses curved double quotation marks and full-width punctuation marks with no surrounding spaces. Outside built-in `sci-propos` locales, French uses guillemets with inner spaces and a narrow no-break space before colons, semicolons, question marks, and exclamation marks, while Traditional Chinese uses corner brackets.

## Scientific Usage and Numbers

- **Confused pairs:** keep distinct `affect` (verb) vs. `effect` (noun), `amount` (mass) vs. `number` (countable), `compose` vs. `comprise` (the whole comprises the parts), `continual` (repeated) vs. `continuous` (unbroken), `farther` (physical distance) vs. `further` (degree), `fewer` (countable) vs. `less` (mass), `its` (possessive) vs. `it's` (`it is`), `lead` vs. `led`, `principal` vs. `principle`, and restrictive `that` vs. non-restrictive `which` after a comma.
- **Misused words and wordy expressions:** avoid `hopefully` for *"it is hoped"*, `plethora` for *"many"* (it means excess), and `simplistic` for *"simple"*. Replace `center around` -> `center on`, `irregardless` -> `regardless`, `is comprised of` -> `comprises` or `is composed of`, `peaked my interest` -> `piqued`, `in order to` -> `to`, and `due to the fact that` -> `because`. Cut unsupported intensifiers (`obviously`, `clearly`, `amazingly`).
- **Tense discipline:** use past tense for executed procedures and empirical measurements (`we measured`, `sensors recorded`) and present tense for mathematical definitions, stable mechanisms, and enduring relationships (`the correlation overpredicts`, `Table 1 lists`).
- **Numbers and units:** pair numerals with explicit units (`5 mm`, `2 mm s⁻¹`), use numerals for values of 10 or more and in quantitative series or comparisons, spell out small non-unit counts in running text (`three trials`), and never start a sentence with a bare numeral.
- **Pronouns and demonstratives:** keep `it` anchored to an unambiguous antecedent, pair `this`/`these` with an accurate shell noun when summarizing complex spans, and avoid vague cross-paragraph `the same`.
- **Abbreviations:** form plurals and decades without apostrophes (`CDs`, `1970s`).

## Citing Sources

- **What to cite:** attribute external ideas, measurements, computations, wording, images, and non-trivial assertions. Widely known disciplinary constants need no citation, whereas specific benchmark values do.
- **Paraphrase over quotation:** paraphrase technical findings accurately in your own words while preserving exact scope and claim strength. Quote verbatim only when exact phrasing carries evidentiary, authoritative, or legal weight. Format quotations of three or more lines as indented blocks without quotation marks.
- **Venue citation style:** follow the target course or journal style (for example, IEEE numbered, Vancouver, or GB/T 7714 for Chinese venues). Alley's default style uses bracketed author–year citations such as `[Perry and Siebers, 1986]` (or `Perry and Siebers [1986]` inside a sentence), cites three or more authors as `first author and others`, and orders references alphabetically. Never guess or fabricate bibliographic metadata.

## Visual Display and Zero-Chrome Formatting (Tufte and `sci-propos`)

Apply high data-ink, zero-chrome visual discipline across tables, figures, equations, and page typography:

- **Type and palette:** default to near-black ink (`#141414`) on white paper (`#ffffff`) with low-chroma neutral grays (`#47484c` captions, `#5e616d` page numbers and footnotes). Restrict an optional single institutional accent color to metadata and links, keeping body, bold, and italic text in near-black ink. Use 10.5 pt serif body text (`Libertinus Serif` or `Noto Serif SC` in Typst, `Cambria` or `SimSun` in Word) paired with bold sans-serif titles and headings (`Inter`, `Noto Sans`, or `Noto Sans SC` in Typst, `Calibri` or `DengXian` in Word). Sans-serif body text is acceptable for emails and on request. Avoid all-caps prose; use italics for English terms and foreign words, and semibold weight (never synthetic italics) in Chinese.
- **Headings and numbering:** use numeric multi-level numbering (`1`, `1.1`, `1.1.1`) by default in reports and papers (disabled in memos and letters), capping heading depth at three levels. In English, keep either title case or sentence case consistent across the document; in Chinese, use sentence style. Keep headings in crisp ink with no decorative underline rules.
- **Paragraphs and alignment:** justify body text by default in both English (with hyphenation) and Simplified Chinese. English uses unindented block paragraphs separated by vertical space; Simplified Chinese uses a two-character first-line indent.
- **Illustrations and tables:** place each figure or table after the paragraph that first cites it, stating what readers should notice. Place figure captions below figures and table titles above tables (`Figure 1` in English, corresponding localized figure/table labels in Chinese, and `A-1` in appendices). Format tables as three-line booktabs tables with tabular numerals and repeating header rows. Prefer direct curve/point labels and small multiples (`cols` in Typst) over detached legends or multi-page figure dumps.
- **Equations:** integrate equations grammatically into surrounding sentences with standard punctuation and define every symbol immediately after first appearance.
- **Zero-chrome restraint:** never add decorative title underlines, colored side-stripe cards, dashed boxes, pill badges, accent-colored body text, or lengthy instructional placeholder blocks.
