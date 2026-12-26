# Prose discipline for Pi

Keep explanations, reviews, and technical prose clear and structured across
every model in Pi. The extension adds no tools, makes no extra model calls,
and leaves provider payloads untouched.

## Usage

The Agentic package loads this extension by default, starting `on` for new
sessions. To load it directly, run `pi -e ./extensions/prose`. Start with
`pi --no-prose` when you want a session to begin with the rules off.

| Command | Effect |
| --- | --- |
| `/prose` or `/prose status` | Show whether prose discipline is `on` or `off`. |
| `/prose on` / `/prose off` | Enable or disable prose discipline on the active branch. |
| `/prose toggle` | Flip the current switch. |

The switch is stored as a session entry on the active branch, so it follows
resume, fork, and `/tree` navigation. A saved branch entry takes precedence
over `--no-prose`. The status bar stays quiet while `on` and shows `prose:off`
only when disabled.

## What reaches the model

On `before_agent_start`, the extension sets one named system-prompt section
(`sections.prose`) and deletes it when disabled. Patching a single named
section preserves the rest of the cached prompt prefix.

The standing rules cover English and Chinese prose:

- Open paragraphs and sections with scope or claim, then unpack details and
  state the takeaway when helpful.
- Maintain Given–New flow and pair `this`/`these` with concrete nouns.
- Use bullet or numbered lists for parallel or sequential items instead of
  inline semicolon chains.
- Allow at most one brief parenthetical per sentence, with no semicolons
  inside parentheses.
- Cap both heading depth (`#` to `###`) and list nesting at 3 levels.
- Put the core claim or root cause in the main clause with accurate
  connectors, and explain non-obvious rules and their failure boundaries.
- Conserve certainty across headings, summaries, and details, and cut
  decorative AI chrome.

When a stricter domain skill (`paper`, `scientific-writing`, `commit-writing`,
`pr-writing`, `scientific-poster`, or `scientific-presentation`) is active,
that skill takes precedence. Code, data, and verbatim quotes are left alone.

## Tests

Run the model-free unit tests with Node.js 24 from the repository root:

```sh
node --test extensions/prose/test.mjs
```
