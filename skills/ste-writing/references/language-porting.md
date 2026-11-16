# Porting the rules to another language

ASD-STE100 is an English standard. Its 900-word dictionary, American spelling,
parts of speech and punctuation are English. Do not translate the dictionary.
Port the sentence engineering, then calibrate the reading limits for the target
language.

Chinese is the worked example in this skill. The same procedure applies to any
language with a written technical register.

## 1. Separate what transfers from what does not

These rules transfer:

- one claim per sentence.
- actor before verb.
- a verb for the action, not a nominalization.
- one term per concept.
- short modifiers before the head noun, or a phrase after it.
- one topic per paragraph, six sentences maximum.
- measured claims instead of empty evaluation.
- exact text: quotations, formulas, code, identifiers, numbers and units.

These rules do not transfer:

- the controlled dictionary and its approved meanings.
- spelling.
- English punctuation.
- the word caps as word counts.
- the passive ban as a grammatical category.

## 2. Set a sentence cap

The English caps are 20 words for a step and 25 for an explanation. They limit
reading load, not grammar. A language with shorter words needs more words for
the same reading load. A language with longer words needs fewer.

1. Collect 20 to 50 paragraphs of edited technical prose in the target language
   and field. Use published papers, manuals or documentation, not drafts.
2. Count the words or characters in each sentence.
3. Find the median and the 75th percentile.
4. Set the explanatory cap near the 75th percentile. Set the procedural cap about
   20 percent lower.
5. Test the cap on ten real sentences. If most need a split, the cap is too low.
   If none do, it is too high.
6. Record the cap and the corpus in the language reference page.

For Chinese, the working values are 40 characters for a step and 55 for an
explanation. They are estimates from the English caps, not standard values.

## 3. Map the failure modes

Each language fails in its own way. List the five edits an editor makes most
often, then write one check for each. A failure mode is useful when a reader can
point to the mark that causes it.

For Chinese, the list is comma stacking, shell verbs, shell passive, empty
evaluation, 的 chains, nominalization, connector skeletons, punctuation, term
drift and paragraph length. [chinese-rules.md](chinese-rules.md) gives the checks.

For a new language, start with these questions:

- Does the language mark the passive with a particle, an auxiliary or a word
  order? Which form hides the actor?
- Does it build long modifiers before the noun? Where is the split?
- Does it use empty verbs such as "do", "make" or "carry out"? Which ones replace
  a real verb?
- Does it use formulaic praise? Which phrases carry no measurement?
- Does it use full-width or half-width punctuation? Where does a space belong?
- Does it rotate synonyms to avoid repetition? Which term is the canonical one?

## 4. Keep the checker honest

[ste_check.py](../scripts/ste_check.py) checks English and Chinese. It uses
regexes and a CJK character count. It does not parse either language.

For another language, add a tokenizer and the language-specific regexes, or use
the manual checks and leave the script alone. Do not claim that the checker
certifies compliance. It names candidates. The writer decides.

## 5. Keep the section short

The always-on section can carry one short paragraph per language. Do not paste
the full mapping into it. The skill carries the detail. The section carries the
rules worth repeating every turn.
