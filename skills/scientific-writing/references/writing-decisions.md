# Scientific Writing Decisions

Read this reference when planning, drafting, or restructuring scientific and engineering prose across lexical, sentence, paragraph, synthesis, and section scales. Every rule states when it applies, what evidence to inspect, what action to take, when to retain an alternative pattern, and how to verify the result.

## How to Use These Decisions

Apply these six interdependent levels iteratively while drafting, and pass every substantive revision through the seven-dimensional semantic-fidelity gate and missing-information status rules in [SKILL.md](../SKILL.md). Treat writing principles (`P01`–`P24`) as context-sensitive guidelines rather than rigid word bans, and follow target-journal or course rules whenever they override generic defaults.

## Level 1: Register and Evidential Stance

Lexical calibration secures precision and credible authority without decorative formality or unsupported hype.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W1.1 Lexical precision (`P01`, `P05`)** | Draft notes rely on vague nouns (`things`, `some problems`), colloquial quantifiers (`lots of`), or informal phrasal verbs (`look at`, `find out`). | Source measurements, variable definitions, entities, and study scope. | Name exact variables, quantities, conditions, and concrete single verbs (`examine`, `determine`, `decrease`). | Keep plain familiar words when obscure synonyms add no precision; leave unstated variables open instead of inventing metrics. | Confirm every entity and metric matches primary sources without invented precision. |
| **W1.2 Formal written mode (`P02`, `P03`, `P10`)** | Drafting formal manuscripts or reports, or adapting spoken presentation notes into written prose. | Target genre (manuscript vs. talk script) and whether text is author prose or quoted speech. | Use uncontracted forms (`do not`, `cannot`), declarative claims, and compact phrasal packaging rather than oral signposts (`Let me begin...`). | Keep contractions inside verbatim quotes, transcripts, or spoken scripts; keep questions in titles, research-question subsections, or literature reviews. | Confirm author prose uses formal written register and removes conversational fillers. |
| **W1.3 Objective tone and focus-based voice (`P04`, `C.1`)** | Choosing active versus passive voice or removing subjective modifiers (`obviously`, `clearly`, `amazingly`). | Informational focus of the sentence, section role, and target-journal style guide. | Remove unsupported subjective adverbs. Use passive voice to foreground procedures or objects (`Sensors were calibrated`) and active voice when researcher agency, ethics decisions, or study goals are focal (`We measured...`, `We did not obtain...`). | Retain past passive as a process-focused default in Methods when expected by the venue; retain active first-person plural (`we demonstrate`) where standard. | Verify that voice aligns with intended subject focus and satisfies venue policy. |
| **W1.4 Traceable evidence, calibrated certainty, and missing-information status (`P06`, `P07`, `C.2`, `L01`)** | Making evaluative judgments, generalizing findings, summarizing conclusions, or reporting absent evidence. | Study design (observational vs. controlled, simulation vs. measurement), sample scope, cited references, and explicit notes on why any item is absent. | Attach traceable citations near supported judgments. Match qualifiers (`suggests`, `under these assumptions`, `limits generalization`) to actual scope. Where supported, distinguish `unreported`, `unavailable`, `unmeasured`, `uncomputed`, `unverified`, and `excluded` explicitly, keep source wording when no narrower label fits, and never infer that an analysis was not performed merely because its results were not supplied. | Retain strong unqualified verbs for directly verified facts so accurate results are not under-stated. | Check headings, Abstract, Discussion, and Conclusion independently to confirm none escalate body-text certainty or misclassify unreported items as unperformed. |
| **W1.5 Warranted connectors (`P08`)** | Linking clauses with `because`, `therefore`, `although`, `whereas`, or simple coordinators (`and`, `but`, `so`). | Experimental or logical evidence showing whether the relation is causal, purposive, concessive, contrastive, sequential, or parallel. | Choose the connector matching the verified relation (`because` for verified cause, `to` for design purpose, `whereas` for contrast, `although` for concession, `helped limit` for partial contribution). | Retain `and`, `but`, and `so` when logical links are clear; use `and` for chronological steps or parallel facts without forcing `because` or `although`. | Ask whether removing the connector changes the evidential claim, and reject fabricated causal links. |
| **W1.6 Four post-writing sentence checks (`P09`)** | Checking dense, high-stakes, or newly drafted sentences. | Draft sentence alongside its surrounding paragraph and primary evidence. | Check four questions: what core message the sentence conveys, whether logical relationships are visible, whether words are accurate rather than merely formal, and whether certainty matches the evidence. | Keep compact sentences unchanged when all four answers are clear and accurate. | Confirm no sentence passes merely because it sounds formal or long. |

## Level 2: Clause Hierarchy and Modification

English sentences signal priority through grammatical rank rather than clause length or flat verb chaining.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W2.1 Post-nominal modification (`P11`, `P24`)** | Translating or drafting long relative, participial, or infinitival modifiers before an English head noun. | Head noun and the length and attachment of its modifiers. | Place long clausal or phrasal modifiers after the head noun (`policies introduced last year to reduce latency`). Treat cross-linguistic packaging differences strictly as learnable syntactic options, never cultural or cognitive traits. | Keep short adjectives and compact compound noun modifiers before the head noun (`a reliable solver`, `a three-node cluster`). | Read aloud to confirm the head noun arrives early and modifiers attach unambiguously. |
| **W2.2 Main-clause focus and action ranking (`P12`)** | Draft strings equal-weight verbs with repeated `and` or buries the finding inside a non-restrictive `which` clause or nested finite clauses. | Core finding, supporting method or purpose, and whether procedural detail is required by the section. | Place the core finding in the main clause (or a `that`-complement such as `Our results show that...`) and demote background steps to prepositional phrases, `by + -ing`, infinitives, or past-participle modifiers. Split overcrowded sentences. | Keep chronological `and` coordination for sequential procedural steps, and retain step-by-step verbs in Methods where reproducibility requires them. | Confirm every opening `-ing` or `-ed` phrase matches the grammatical subject of the main clause (no dangling modifier). |
| **W2.3 Discourse-sensitive clause ordering (`P13`)** | Deciding whether to place a warranted `because` or `although` clause before or after the main clause. | Preceding sentence topic and intended emphasis of the current sentence. | State result before cause when leading with a decision or finding; front a warranted `because` or `although` clause when bridging directly from the prior sentence's context. | Retain cause-first order whenever it yields cleaner Given–New continuity from the previous sentence. | Verify both continuity from the prior sentence and evidential warrant for the causal or concessive link. |

## Level 3: Inter-Sentence Information Flow and Cohesion

Micro-level cohesive ties help readers track referents across adjacent sentences, whereas macro-level coherence depends on logical argument order.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W3.1 Given-before-new progression and entity anchoring (`P16`)** | Adjacent sentences open with abrupt, unanchored topics, or recurring identifiers change aliases across sections. | Previous sentence's closing information (rheme), paragraph topic, shared specialist knowledge, and recurring entity names. | Open each sentence with familiar context—a repeated key term, clear pronoun, warranted shell noun, or shared specialist concept—before introducing new information. Anchor recurring mappings (hardware models, architecture generations, benchmark parameters) once on first mention. | Keep deliberate topic shifts at section or sub-argument transitions, and keep openings already grounded in specialist background knowledge. | Trace sentence openings across the paragraph to verify continuous anchoring or intentional signposted shifts. |
| **W3.2 Reference, substitution, ellipsis, and shell nouns (`P15`)** | Sentences repeat long clauses verbatim, open with an ambiguous bare `This`, `These`, or `It`, or rely on cross-paragraph `the same` or unanchored `also`. | Exact antecedent span, distance across paragraph breaks, and whether a summary noun accurately classifies the span. | Pair `this`/`these` with an accurate shell noun (`this discrepancy`, `these constraints`) when summarizing a complex span, name referents explicitly across paragraph breaks, or use clause-local substitution (`one`, `doing so`) and recoverable ellipsis where concise. | Keep plain wording, clear pronouns, or repeated key terms when a shell noun would sound forced or smuggle in an unverified judgment. | Verify that every demonstrative + shell noun points uniquely to its antecedent without shifting scope. |
| **W3.3 Macro-coherence checks (`P14`)** | A multi-paragraph draft has surface transitions (`However`, `Therefore`) yet feels disorganized or repetitive. | Paragraph sequence, headings, and the central claim of each paragraph. | Build an outline before drafting or extract a reverse outline afterward, and seek independent peer review when stakes are high. | Keep brief self-evident notes lightweight without heavy structural apparatus. | Confirm the reverse outline moves cleanly from context to evidence to qualified takeaway without hidden logical leaps. |

## Level 4: Paragraph Control

Every paragraph needs an identifiable scope so specialist readers can verify its function on first pass.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W4.1 Topic sentence, unity, and paragraph structure (`P17`)** | A paragraph opens with a narrow detail, shifts mid-paragraph to a tangent, or stacks inline semicolon lists and dense parentheticals. | Paragraph purpose, supporting sentences, list structure, and whether the paragraph introduces a bridge, enumeration, or claim. | Draft a topic sentence combining a **topic** and a **controlling idea** wider than the supporting sentences (General -> Specific, adding a closing takeaway only when it synthesizes a consequence rather than repeating the opener). Keep paragraphs readable (typically 7–11 lines, rarely over 15), use bullet or numbered lists for 3+ parallel or ordered items instead of semicolon chains, separate clean item lists from explanatory paragraphs, omit first-person `I` in claim topic sentences, and cut off-topic tangents. | Keep a non-initial topic sentence when a brief transitional opener is warranted; keep existential `there` (`There are three sources of error...`) when enumerating items, placing the controlling idea before the topic. | Verify that every supporting sentence develops the stated controlling idea and that the topic sentence works cleanly in a reverse outline. |

## Level 5: Multi-Source Synthesis

Literature sections advance the research question by relating multiple studies rather than summarizing one paper per paragraph.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W5.1 Synthesis over summary (`P18`)** | Literature paragraphs cite only one source each or list studies sequentially without stating how they relate. | Review genre (embedded in a paper vs. standalone review), research question, source designs, and empirical evidence types. | Group multiple sources by theme, method, chronology, or theory to draw a broader explanatory or argumentative point. Evaluate source strengths and weaknesses, keep outliers visible, and distinguish peer-reviewed empirical studies from practitioner advice or secondary reviews. | Keep a single-source paragraph only when one foundational study or method requires focused technical unpacking before comparison. | Check that no link is fabricated between unrelated sources, that search and selection methods appear in standalone reviews where expected, and that argumentative framing fits disciplinary norms. |

## Level 6: IMRaD Section Architecture and Visual Display

Align section content, tense, epistemic boundaries, and Tufte zero-chrome visual presentation with scientific inquiry and target-venue conventions.

| Rule | Trigger | Evidence to inspect | Action | When to retain alternative | Verification |
|---|---|---|---|---|---|
| **W6.1 Title, Abstract, Introduction, and Appendices (`P19`)** | Structuring front matter, background, or bulky supporting inventories. | Research question, key findings, paper roadmap, and secondary tables or lists. | Draft a scope-specific Title and a concise, quantitative, self-contained Abstract last covering what was done, how, key numbers, and qualified conclusions (avoiding descriptive table-of-contents abstracts). Structure Introduction around problem and significance, synthesized literature gap, objective, and document map (~10% heuristic for empirical articles). Move flow-interrupting inventories to Appendices, each referenced in text with its own framing. | Follow venue-specific abstract formats (structured abstracts, word limits) and article-length norms. | Confirm the Abstract stands alone and matches body-text numbers and certainty. |
| **W6.2 Reproducible Methods (`P20`, `C.1`)** | Documenting study design, corpus or subjects, hardware or software, procedures, or analysis. | Experimental or computational protocol, versions, parameters, inclusion/exclusion rules, ethics, and GenAI use. | Organize logically in past tense (~15–20% heuristic for empirical articles) with no findings mixed in. When forward-referencing a Results figure or table to clarify a protocol, keep the main clause on the method. Distinguish descriptive from analytic designs, detail new procedures while citing established ones briefly, omit irrelevant context, address validity/reliability, and disclose substantive GenAI use where applicable. | Follow journal placement (for example, Methods after Discussion) and use active clauses where ethics responsibility or study goals are focal. | Confirm an independent specialist could reproduce the run without unstated parameters or premature results. |
| **W6.3 Objective Results and Tufte zero-chrome visuals (`P21`, `C.1`, `C.2`)** | Reporting quantitative or qualitative findings, integrating equations, and designing tables or figures. | Primary data, negative findings, visual outputs, units/denominators, equations, and journal section format. | Report findings objectively in logical order tied to the research question using clear topic sentences. Include relevant negative findings, apply statistical tests where applicable, treat `data` as plural, and reference every figure and table before it appears. Maximize data-ink ratio: use three-line booktabs tables with tabular numerals for exact lookup and directly labeled plots or small multiples for trends and comparisons, keeping units and denominators explicit. Integrate equations into sentences with punctuation and define every symbol immediately after. Avoid decorative chrome (colored side stripes, dashed boxes, pill badges, accent-colored body prose). | Allow interpretive qualitative presentation, combined Results-and-Discussion sections, or a brief orienting procedural opener when target-journal norms call for them (keeping observations distinct from hypotheses). | Verify every visual is referenced before appearance, captions sit below figures and titles above tables, prose does not merely duplicate raw tables, and units/denominators are explicit. |
| **W6.4 Critical Discussion (`P22`, `C.1`)** | Interpreting findings, comparing literature, and bounding limitations. | Research objectives, individual findings, prior studies, unexpected results, and methodological limits. | Open with key findings tied to the research objective. Pair each finding (or logical group) with research-question and literature context, explaining *how* results agree or differ rather than writing vague agreement claims (`results agree with XYZ`). Weigh alternative explanations, explain why findings remain boundedly useful despite limitations, and propose concrete next steps. | Keep external literature anchored to your own findings rather than writing detached summaries of prior work. | Confirm no new unintroduced data enter Discussion and no limitation is hidden or overstated. |
| **W6.5 Concise Conclusion (`P23`, `C.1`)** | Closing a manuscript or report. | Research question, verified findings, main limitations, and next steps. | Synthesize whether the research question was answered, key implications, limitations, and next steps concisely (typically one paragraph, never longer than Discussion) with no new evidence or citations, reaching a stable plateau rather than an inflated peak. | Integrate Conclusions as a closing `"In summary..."` paragraph inside Discussion when the target journal omits a separate Conclusion heading. | Verify zero new citations, zero new numbers, and exact certainty match with body text. |

## Sentence-Craft Targets and Openers (Alley's Principles)

Empirical comparisons of AI-generated engineering summaries against human revisions (Alley, Hobrom, and Sijwali, 2026) found that AI drafts tend toward longer sentences (22.2 vs. 19.9 words), longer words (6.1 vs. 4.9 characters), and heavy subject-first repetition (85% subject openers). Use these quantitative targets as drafting diagnostics rather than rigid quotas:

1. **Concise, varied sentences:** aim for mean sentence length under 20 words with genuine rhythm (mixing 10-word and 25-word sentences). Never stack 4–6 choppy simple sentences when combining related clauses makes a contrast, concession, or causal hierarchy clearer.
2. **Concrete words and active verbs:** prefer active verbs over heavy nominalizations (`identify` over `identification`, `portable` over `portability`) while retaining warranted shell nouns (`this bottleneck`, `these constraints`) when they compress prior context cleanly.
3. **Varied openers:** keep subject-first openers near or below roughly half of sentences when natural, choosing openers that state the true logical link.
4. **Restrained participial endings:** avoid trailing participial filler (`, enabling ...`, `, ensuring ...`, `, highlighting ...`) that flattens causal or structural claims.
5. **Exact scope:** state what the documented work achieved rather than projecting future project goals onto current results.

Sentence openers and transition functions adapted from Alley's sentence-variety framework:

| Category | Patterns |
|---|---|
| **Basic openers** | Subject; prepositional phrase (`In the second test, ...`); adverb (`However, ...`); dependent clause (`Because the flow separated, ...`); infinitive phrase (`To reduce the loss, ...`) |
| **Sophisticated openers** | Gerund phrase (`Measuring the loss directly ...`); participial phrase (sparingly, matching the main subject); correlative pair (`Not only ..., but also ...`); clause as subject (`What we found was ...`) |
| **Occasional openers** | Double comparative clause (`The higher the speed, the larger the loss`); framed question; appositive; adjective phrase |
| **Transitions by function** | **Continuation:** `also`, `in addition`, `therefore`, `consequently`; **Pause:** `in other words`, `for example`, `in particular`, `likewise`; **Reversal:** `however`, `in contrast`, `conversely`, `granted`, `alternatively` |

When checking a high-stakes English draft, measure sentence metrics rather than guessing (write the excerpt to project-local `tmp/text.txt` and run with `uv`):

```sh
uv run --no-project python3 - <<'EOF'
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

Treat `letters per word` as a draft-to-draft trend check rather than a direct match to the published characters-per-word figure, and never chop a clear technical sentence solely to move a metric.

## Reconciling Divergent Conventions (`C.1`, `C.2`)

When generic guidelines conflict with each other or with a published venue's style, resolve the tension by communicative function and venue policy:

- **Methods voice:** adopt past passive as a process-focused baseline when describing protocols, and switch to active clauses where researcher agency, ethics decisions, or study goals are focal, deferring to journal style guides.
- **Results–Discussion boundary:** keep measurements, simulated outputs, prior literature, and mechanistic hypotheses visibly separate even in journals with combined sections or Methods-last layouts.
- **Raw data versus summaries:** report concrete uninterpreted findings in Results without dumping unprocessed raw-data tables that belong in visual summaries or appendices.
- **Published-model fallibility:** never copy grammar errors, singular `data`, or unchecked discrepancies blindly from a published article; verify internal numbers across Results, figures, tables, and Discussion before submission.
