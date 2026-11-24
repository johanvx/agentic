# An Introduction outline should show why the work matters

A peer who reads the Introduction should be able to answer two questions. Why does the problem still matter given the closest existing method? What evidence from this paper could change an engineering decision? Discuss those questions with the author before refining the prose.

## Start with a concrete task and arrive at a testable question

In the stage 03 outline, answer each question below in one paragraph. A note such as “introduce the background” does not give a peer a claim to discuss. Write each answer as full sentences: one English paragraph, then its Chinese translation of the same paragraph.

| Reader's question | What the outline should explain | Budget (words) |
| --- | --- | --- |
| Who needs the answer? | Name a calculation or engineering decision. State the required accuracy, acceptable cost, or range of conditions. Explain the consequence if the method does not meet that requirement. | 140–180 |
| How do researchers address the problem today? | Explain why the closest method is a reasonable choice, which part it solves, and under what assumptions. Organize prior work by approach rather than by author. | 170–210 |
| What remains unresolved? | Specify the conditions under which existing evidence leaves a question open. Distinguish an observed error from a model assumption or a quantity the authors did not report. Group prior work by the limitation it shares. | 330–400 |
| Why take this approach? | State the research question. Explain which design choice addresses the difficulty and why. A solver name or feature list does not supply that explanation. | 140–180 |
| What would count as an answer? | Link each contribution to a methods paragraph and a criterion, figure, table, or controlled comparison. Limit results to the conditions tested. For a planned experiment, state the question and record the pending work. | 90–120 |

The section totals 900 to 1100 words. Only two sentences may argue that the field matters. By the end of the second paragraph the reader must reach the concrete bottleneck of neutron transport or CPU HPC, not the statement that high-fidelity simulation matters. The third paragraph carries the argument and is the longest one.

The outline version is provisional. Stage 2C rewrites this section against the final results. Keep the sequence of arguments and the design decisions, and replace every `[DATA_TBD: E# | ...]` and `[CITE_NEEDED: topic]` with verified content. A stub is the correct content while a number or a key is missing. Do not invent a number to make the paragraph read smoothly.

Consider axial flux variation near a control rod. The axial approximation in a 2D/1D method does not by itself justify Direct 3D MOC. Does the approximation change the conclusion about pin power under the target conditions? If the literature offers no comparable result, frame the study as a test of that difference. Do not promise greater accuracy.

## Cite inside the paragraph, then list every key again

Write the citation in the sentence: `[@boyd2014_openmoc]` or `[@key1; @key2]`. The advisor reads a claim and its support together, and stage 2C inherits the same position. Then list every key once in References, one key per line, with a Chinese line below it that says which claim it supports or qualifies. Keep the exact page anchor in `paper/context/05_lit_matrix.md`, not in the outline.

- Use 12 to 18 keys in the section. Discuss four to six of them in detail and cite the rest in groups.
- Every external literature claim carries a key, and every key must genuinely support that exact claim. Never attach decorative or mismatched citations to textbook definitions or to your own benchmark parameters (such as step sizes).
- A quoted sentence needs its page anchor, written as `[@key, p. 12]`.
- Group work by the limitation it shares. “A did this, B did that” is a list, not a critique.
- Do not open on “recent advances”, “with the development of”, “in recent years”, or an appeal to deep learning. State the problem.
- Do not use a number from one method as a bound for another. A 2D/1D bias in pcm is not the accuracy bound of a 3D MOC solver.
- Report numbers under rules 7 and 8 of `references/ane_pne_style_policy.md` §2: no false precision, and keep percentages and percentage points apart.
- A number taken from another paper keeps that paper's basis and anchor. A number from this work comes from `paper/context/03_results.md`.

## Use each literature search to test a claim

1. Turn the most contestable sentence into a search question. For example: “Which study compared pin power under the same geometry and convergence criteria?”
2. Combine terms for the operating conditions, method variants, and observable. Repeat the search with terminology from competing approaches. During stage 03 screening, record only candidate papers and reasons to retain them.
3. Trace the closest paper back to its baseline and forward to later papers that cite it. Look for a result that would close the proposed gap, not just evidence that supports it.
4. In stage 01, check the full text. Record conditions, comparison metrics, and page anchors in the existing matrix. Use `Not Reported` for missing information. An omission does not establish that a method failed. Keep `[ABSTRACT_ONLY]` when only the abstract is available.
5. Revise the original claim. Retain it if a human verifies comparable evidence. Narrow it if conditions differ. Change the question if prior work already answers it. For missing evidence, add `[LIT_TODO: L# | ...]` to the existing backlog. Specify what evidence would resolve it. Do not create a second matrix.

## Dissect one model paper before writing

Do not write the section from a blank page. Take the structure model that phase 0 recorded in `paper/scope.md`.

1. Read that paper's introduction paragraph by paragraph.
2. For each paragraph, record the action it performs and how many citations it carries.
3. Write the result into `paper/scope.md` under `Model paper introduction anatomy`, one line per paragraph.
4. Write this paper's section with the same sequence of actions and your own evidence. Copy the argument moves, never the sentences, the claims, or the numbers.

When the model paper is an extension of earlier work by the same group, use it for structure only, and still critique the line of work it belongs to.

## Ask readers for a decision that could change the outline

Ask a reader from an adjacent field to explain who needs the answer in their own words. Ask a specialist to identify the strongest alternative explanation or a missing baseline. If both readers recall only the method name, revise the opening paragraph to clarify the task and its consequences.

Give the advisor a choice with implications for the evidence. For example: “Should we focus on accuracy without the axial approximation, or on the cost of removing it? If accuracy is the focus, which matched comparison would establish the difference?” Record the open choice in an HTML comment after the relevant Chinese paragraph. After the discussion, revise the claim and sync missing evidence to the backlog. Discussion does not constitute approval to draft.

## Anti-patterns

- More than two sentences on why the field matters.
- A one-line topic sentence where a paragraph of argument belongs.
- Restating the Abstract, or announcing the structure of the section.
- Promising more than the paper delivers: a contribution with no section, a claim with no result.
- A contribution list that does not map to Sections 2 and 3.
- Quoting another method's error in pcm as this method's accuracy bound.
- “We could not find any work, so nobody has done it.” Name what the closest work cannot do instead.

## Sources and scope

The [HKU resource index](https://i.cs.hku.hk/~heming/misc/methods.html) collects guides to systems research and writing. These guides inform the workflow, not the reactor physics claims. The paragraph sequence, the budgets, and the anti-patterns are this skill's calibration, not a rule stated in either guide.

- [Writing Technical Articles](https://www.cs.columbia.edu/~hgs/etc/writing-style.html) distinguishes the problem, prior work, novelty, and results. It recommends readers with different levels of expertise. Here, one reader tests the motivation and another tests the technical claim.
- Gernot Heiser's [style guide](https://gernot-heiser.org/style-guide.html) and [Systems Benchmarking Crimes](https://gernot-heiser.org/benchmarking-crimes.html) cover order of sections, benchmarking, and numeric reporting. Apply the baseline check at outline stage: do not claim an advantage without comparable conditions.
