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

The standing defaults cover English and Chinese prose as context-sensitive
guidelines rather than rigid overrides:

- Open sections and paragraphs with scope or claim by default, unpacking
  details below and closing with a takeaway when helpful while allowing brief
  bridges, enumerations, or deliberate topic shifts.
- Maintain Given–New flow and pair ambiguous bare `this`/`these` with concrete
  nouns without forcing awkward shell nouns.
- Prefer bullet or numbered lists for parallel or sequential items over inline
  semicolon chains, and keep parentheticals brief with no internal semicolons.
- Keep heading depth (`#` to `###`) and list nesting at 3 levels or fewer
  unless a venue template requires otherwise.
- Foreground the core claim or root cause with warranted connectors, and
  explain non-obvious rules and their failure boundaries.
- Conserve certainty across headings, summaries, and details, avoid inferring
  unperformed work from unreported information, and cut filler or decorative
  AI chrome without degrading precision.

When a domain skill (`paper`, `scientific-writing`, `prose-review`,
`commit-writing`, `pr-writing`, `scientific-poster`, or
`scientific-presentation`) or a justified disciplinary or venue convention is
active, that guidance overrides these defaults. Code, data, verbatim quotes,
and already effective prose are left untouched.

## Tests

Run the model-free unit tests with Node.js 24 from the repository root:

```sh
node --test extensions/prose/test.mjs
```
