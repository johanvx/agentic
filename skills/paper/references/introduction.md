# An Introduction outline should show why the work matters

A peer who reads the Introduction should be able to answer two questions. Why does the problem still matter given the closest existing method? What evidence from this paper could change an engineering decision? Discuss those questions with the author before refining the prose.

## Start with a concrete task and arrive at a testable question

In the stage 03 outline, answer each question below. A note such as “introduce the background” does not give a peer a claim to discuss. As a default, give each answer one short English paragraph followed by its Chinese translation. Combine answers when the connection remains clear.

| Reader's question | What the outline should explain |
| --- | --- |
| Who needs the answer? | Name a calculation or engineering decision. State the required accuracy, acceptable cost, or range of conditions. Explain the consequence if the method does not meet that requirement. |
| How do researchers address the problem today? | Explain why the closest method is a reasonable choice, which part it solves, and under what assumptions. Organize prior work by approach rather than by author. |
| What remains unresolved? | Specify the conditions under which existing evidence leaves a question open. Distinguish an observed error from a model assumption or a quantity the authors did not report. |
| Why take this approach? | State the research question. Explain which design choice addresses the difficulty and why. A solver name or feature list does not supply that explanation. |
| What would count as an answer? | Link each contribution to a methods paragraph and a criterion, figure, table, or controlled comparison. Limit results to the conditions tested. For a planned experiment, state the question and record the pending work. |

Consider axial flux variation near a control rod. The axial approximation in a 2D/1D method does not by itself justify Direct 3D MOC. Does the approximation change the conclusion about pin power under the target conditions? If the literature offers no comparable result, frame the study as a test of that difference. Do not promise greater accuracy.

## Use each literature search to test a claim

1. Turn the most contestable sentence into a search question. For example: “Which study compared pin power under the same geometry and convergence criteria?”
2. Combine terms for the operating conditions, method variants, and observable. Repeat the search with terminology from competing approaches. During stage 03 screening, record only candidate papers and reasons to retain them.
3. Trace the closest paper back to its baseline and forward to later papers that cite it. Look for a result that would close the proposed gap, not just evidence that supports it.
4. In stage 01, check the full text. Record conditions, comparison metrics, and page anchors in the existing matrix. Use `Not Reported` for missing information. An omission does not establish that a method failed. Keep `[ABSTRACT_ONLY]` when only the abstract is available.
5. Revise the original claim. Retain it if a human verifies comparable evidence. Narrow it if conditions differ. Change the question if prior work already answers it. For missing evidence, add `[LIT_TODO: L# | ...]` to the existing backlog. Specify what evidence would resolve it. Do not create a second matrix.

Keep citekeys out of the outline body. In References, use the Chinese line below each citekey to identify the claim it supports or qualifies. Keep the exact source anchor in the literature matrix.

## Ask readers for a decision that could change the outline

Ask a reader from an adjacent field to explain who needs the answer in their own words. Ask a specialist to identify the strongest alternative explanation or a missing baseline. If both readers recall only the method name, revise the opening paragraph to clarify the task and its consequences.

Give the advisor a choice with implications for the evidence. For example: “Should we focus on accuracy without the axial approximation, or on the cost of removing it? If accuracy is the focus, which matched comparison would establish the difference?” Record the open choice in an HTML comment after the relevant Chinese paragraph. After the discussion, revise the claim and sync missing evidence to the backlog. Discussion does not constitute approval to draft.

## Sources and scope

The [HKU resource index](https://i.cs.hku.hk/~heming/misc/methods.html) collects guides to systems research and writing. These guides inform the workflow, not the reactor physics claims. The paragraph sequence above is a recommendation for this skill, not a rule from either guide.

- [Writing Technical Articles](https://www.cs.columbia.edu/~hgs/etc/writing-style.html) distinguishes the problem, prior work, novelty, and results. It recommends readers with different levels of expertise. Here, one reader tests the motivation and another tests the technical claim.
- Gernot Heiser's [Systems Benchmarking Crimes](https://gernot-heiser.org/benchmarking-crimes.html) examines baseline selection and unfair performance comparisons. Apply that check at the outline stage: do not claim an advantage without comparable conditions.
