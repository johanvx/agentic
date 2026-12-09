---
name: ste-writing
description: Write or revise English or Chinese technical and academic prose to ASD-STE100 Issue 9 at research strength, for computer-science and academic work, with a porting guide for other languages. Applies the 20-word and 25-word sentence caps, one action per step, active voice, one term per concept, and the semicolon and Latin-abbreviation bans, while keeping the hedges, citations and field terms that research claims need. Use for papers, theses, reports, READMEs, documentation, code comments, reviews, and any draft that must read as controlled technical English.
compatibility: python3 on PATH for the optional checker. No network access needed.
---

# STE writing

ASD-STE100 Simplified Technical English, Issue 9 (15 January 2025), is 53 writing
rules in nine sections plus a controlled dictionary of about 900 approved words.
It was written for aircraft maintenance instructions, for a reader who must act on
the text, may not read English well, and cannot ask the writer what a sentence
meant. A paper, a README, an API reference and a review request put the reader in
the same position.

Issue 9 also covers this scenario directly. Computer-science vocabulary is in
technical noun category 19 and technical verb category 2. The standard names the
academic world among the fields that now use it. That is why one calibration
covers both halves of the work.

The standard's dictionary is copyrighted. This skill does not reproduce it, but it
does carry the rules. [references/ste-rules.md](references/ste-rules.md) paraphrases
all 53, with a note on what to relax for research prose.

## Division of labor

`scientific-writing` decides what the text should be: content, organization, and
the shape of an email, report, or paper. This skill decides how to build each
remaining sentence. Run the document skill first. A sentence that should not
exist is not worth rewriting.

In Pi, the optional `output-discipline` extension injects the short form of these rules into every
reply while the switch is on. This skill carries the full rule set, the field
exceptions, and the standalone checker for any draft longer than a few paragraphs.

## The strength setting

Full compliance is wrong for a paper. The standard allows one approved meaning per
word, which would strip the vocabulary of a field. It bans the passive in
descriptions unless the agent is unknown, which would hide the method that did the
work. It has no way to say "the evidence is weak here". Applied at 100%, it
produces writing that underclaims.

Keep at full strength:

- the two sentence caps, 20 words in a procedure and 25 in a description
- one idea per sentence, one action per step
- actor before verb, and a verb instead of a nominalization
- one term per concept, with no synonym rotation
- the three-word limit on multi-word nouns
- no semicolons and no Latin abbreviations
- one topic and at most six sentences per paragraph

Relax, deliberately:

- the dictionary. A field term is a technical noun. Keep it, define it once, then
  use it unchanged.
- the passive, when the actor is the sample, the instrument, or genuinely unknown:
  "The samples were heated to 300 °C."
- hedges that carry a limit: "in the 12 runs tested", "on this dataset". Keep the
  limit. Drop the stack of modals around it.

Never relax: quoted text, code, identifiers, commands, paths, API names, formulas,
citations, reported numbers. The standard treats these as technical nouns or quoted
text. Reproduce them exactly and simplify around them.

A paper that overclaims is a defect. A paper that underclaims is also a defect. The
calibration exists to avoid both.

## The checks, in order of impact

| # | Check | Rule | Fix |
|---|---|---|---|
| 1 | One idea per sentence | 4.1, 6.1 | Split at the second "and then", "which", "while" |
| 2 | Count the words | 5.1, 6.3 | 20 procedural, 25 descriptive; cut or split |
| 3 | Actor before verb | 3.6 | "We measured", "The scheduler assigns" |
| 4 | Verb, not nominalization | 3.7 | "analyze", not "perform an analysis of" |
| 5 | One term per concept | 1.11, 9.4 | Take the first name, reuse it, no synonym rotation |
| 6 | Short noun groups | 2.1, 2.2 | Three words, else "the X of the Y" |
| 7 | Simple verb forms | 3.2, 3.5 | No perfect tense, no -ing as a verb, no phrasal verbs |
| 8 | One action per step | 5.2, 5.4 | Imperative; condition first, comma, then the command |
| 9 | Punctuation bans | 8.1 | No semicolon; write two sentences |
| 10 | No Latin abbreviations | 9 GR-6 | for example, that is, and other items, compare |
| 11 | Paragraph discipline | 6.5, 6.6 | One topic, six sentences |
| 12 | Keep exact text | 1.5 cat. 10, 1.6 | Do not touch quotes, code, formulas, citations |

## Computer science

An identifier is quoted text. Keep case, punctuation and spelling exactly, in code,
in prose and in a table. Never correct a name, translate it, or drop a prefix to
make the sentence shorter.

The interface verbs are technical verbs under category 2: click, enter, install,
update, enable, disable, abort, boot, download, upload, debug. They name an
operation and are allowed there. They are not general verbs. "Enter the token" is
correct. "Enter the discussion" is not.

The standard forbids a technical noun used as a verb (1.7). "Backup the database",
"impact performance" and "leverage the cache" all break it. Write "make a backup of
the database", "affect performance", "use the cache".

Name the actor. "The scheduler assigns tasks to workers." A passive sentence in
system documentation usually hides the component the reader needs to find. Keep the
passive only when the actor is unknown or irrelevant to the reader.

Error and status text: condition first, action second, imperative in the action.
"The connection timed out. Retry with --timeout 30." Not "It seems that a timeout
may have occurred."

Long abstract nouns are the usual failure. "The data processing pipeline
configuration" becomes "the configuration of the data processing pipeline". "The
model performance evaluation methodology" becomes "the method for evaluating model
performance".

Every number carries a unit and an origin: "mean latency 42 ms over 10 runs", not
"latency is low".

## Academic writing

A hedge is data. "The difference was small (2 ms, n = 12)" and "this does not
establish a causal link" stay. Delete "it is important to note", "arguably" and "to
some extent" when they mark no limit.

Citations are technical nouns. Never rewrite an author name, year or title, and
never fold a quoted claim into your own sentence in a way that changes it.

Define once, then reuse. "The scheduler (the component that assigns tasks to
workers)" earns the short name that follows.

The passive is correct when the actor is the sample, the instrument, or unknown:
"The samples were heated", "The traces were collected on 8 nodes". It is wrong when
it hides a decision: "It was decided that three runs were excluded" becomes "We
excluded three runs".

One claim per sentence. If a sentence carries two claims, a reader cannot cite
either half precisely.

"Significant" needs a test. "Novel" and "effective" need a comparison. Without
either, report the measurement instead of the judgement.

Related work: claim, then citation. "Locality-aware scheduling reduces cross-rack
traffic [12]." Not "In [12], the authors proposed a system which..." — that reports
a paper instead of making a claim about the field.

Do not turn a correlation into a cause to save a clause. Split the sentence and
keep the qualification.

## Before and after

**Nominalization.** Before: "We performed an evaluation of the proposed scheduler on
three workloads." After: "We evaluated the scheduler on three workloads."

**Hidden actor.** Before: "It was observed that tail latency increased under load."
After: "We observed a higher tail latency under load." Or, when the observer does
not matter: "Tail latency increased under load."

**Noun cluster.** Before: "the distributed storage system failure recovery
mechanism". After: "the recovery mechanism of the distributed storage system".

**Hedge pile.** Before: "The results might possibly suggest that the approach could
be effective in some cases." After: "The approach reduced the error rate in 8 of 10
cases. The remaining two runs ran out of memory."

**Sentence split.** Before: "Because the scheduler assigns tasks without considering
network locality, which causes cross-rack traffic and reduces throughput in large
clusters, we add a locality-aware policy." After: "The scheduler assigns tasks
without considering network locality. This causes cross-rack traffic and reduces
throughput in large clusters. We add a locality-aware policy."

**Latin abbreviations.** Before: "We test three settings (e.g., 4, 8, and 16
workers, etc.)." After: "We test three settings: 4, 8 and 16 workers."

**Phrasal verb and -ing form.** Before: "After setting up the cluster, we carried out
the tests by running the benchmark." After: "We configured the cluster. Then we ran
the benchmark."

**Semicolon.** Before: "The cache reduces latency; the index reduces CPU time." After:
"The cache reduces latency. The index reduces CPU time."

## Chinese

The dictionary and the spelling rules are English. The sentence engineering
transfers. Chinese fails differently: long modifiers, empty shell verbs,
unmeasured praise, connector skeletons and misplaced 被. The full mapping is in
[references/chinese-rules.md](references/chinese-rules.md). The working rules:

- One idea per sentence. Split a sentence with more than four commas.
- A step takes at most 40 characters. An explanation takes at most 55. These
  estimate the English 20/25-word caps.
- Put the actor first and use fewer 被 sentences. 「系统被部署在 8 个节点上」→
  「我们把系统部署在 8 个节点上」。
- Restore the verb behind a shell verb. 「对结果进行分析」→「分析结果」，
  「进行优化」→「优化」，「开展研究」→「研究」。 Delete the 得到／受到／获得
  passive in the same way.
- No more than two 的 in one noun phrase. Split a long modifier into short
  sentences. 「基于图神经网络的面向大规模异构集群的负载预测方法」→
  「我们提出一种负载预测方法。该方法用图神经网络建模，面向大规模异构集群。」
- Replace empty evaluation with a measurement. 「有效提升性能」→
  「吞吐量从 1.2 万次/秒升到 1.8 万次/秒」。 Delete it when you have no
  measurement.
- Use one term. On first use write 「调度器（scheduler）」, then 「调度器」.
- Use full-width punctuation, no space before a mark, and no semicolon between
  sentences.
- Keep quotations, formulas, code, API names, numbers and units as given.
- Use numbered steps when the order is real. Do not use 「首先／其次／最后」 as a
  skeleton.

## Other languages

The sentence engineering transfers. The dictionary, the spelling rules, and the
English punctuation do not. [references/language-porting.md](references/language-porting.md)
gives the mapping procedure, with Chinese as the worked example.

Start from one idea per sentence, actor before verb, one term per concept,
measured claims, and exact preservation of quotations and numbers. Then set a
sentence cap from edited prose in the target language, and list the failure modes
that are specific to it.

## The editing pass

Run the checker before reading the draft again. (In Pi, when the optional
`output-discipline` extension is loaded, `/discipline check` runs this checker
on the last reply.)

The agent's skill catalog reports this skill's absolute directory. Call the
bundled script by that absolute path because the working directory is the user's
project, not the skill directory:

```sh
SKILL="<absolute directory of the ste-writing skill, from the skill catalog>"
python3 "$SKILL/scripts/ste_check.py" draft.md           # descriptive cap, 25 words
python3 "$SKILL/scripts/ste_check.py" --proc draft.md    # procedural cap, 20 words
python3 "$SKILL/scripts/ste_check.py" --check draft.md   # non-zero exit when it finds a violation
python3 "$SKILL/scripts/ste_check.py" --zh-cap 45 draft.md   # tighter Chinese cap
```

It skips fenced code, inline code, headings and table rows. For English it flags
long sentences, semicolons, Latin abbreviations, passive and progressive forms,
nominalizations, modal piles and paragraph length. For Chinese it flags long
sentences, 4+ comma clauses, shell verbs, 被 and 得到 passives, 的 chains,
nominalizations, and empty praise. It also flags connector skeletons,
semicolons, half-width punctuation and spaces before full-width punctuation.
Treat a finding as a question, not a verdict: the fix is sometimes "split", and
sometimes "keep, because that is a technical noun".

What the script cannot see, check by hand:

1. Term drift. List the five most frequent nouns. Is each one used one way?
2. Claim order. Does every paragraph start with its claim?
3. Exactness. Diff every identifier, number and citation against the source.
4. Read it aloud. Where you run out of breath, rewrite.

## Reference

- [references/ste-rules.md](references/ste-rules.md) — all 53 rules by section, and
  the research-prose exceptions.
- [references/chinese-rules.md](references/chinese-rules.md) — the STE rules mapped
  onto Chinese, the ten checks, and the thresholds that are heuristic.
- [references/language-porting.md](references/language-porting.md) — what transfers
  to another language, what does not, and how to set its sentence cap.
- ASD-STE100 official site, https://www.asd-ste100.org/ — free Issue 9 download,
  FAQ, and the white paper on STE and AI.
- Issue 9 is also on Zenodo with a DOI, which is the citation form to use in a paper.

This skill applies the writing rules only. It does not reproduce the dictionary and
cannot certify compliance with the standard.
