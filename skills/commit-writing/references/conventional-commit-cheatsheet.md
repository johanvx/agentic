# Commit format and trailer guide

Match the repository's existing commit style first (`git log`, `CONTRIBUTING.md`, `.gitmessage`, or commitlint config). When a repository has no established convention—or when Conventional Commits are requested—default to the [Conventional Commits specification](https://www.conventionalcommits.org/). The subject-length and body-wrapping preferences below are this skill's style choices, not requirements of the specification.

## Common repository subject conventions

| Ecosystem / Project | Subject pattern | Example |
|---|---|---|
| Conventional Commits (default) | `<type>[optional scope][!]: <imperative summary>` | `fix(cache): drop stale lookup entries` |
| Linux kernel | `<subsystem>: <imperative summary>` | `mm/page_alloc: avoid redundant zone scan` |
| Apple Swift | `[<component>] <imperative summary>` | `[stdlib] Avoid extra copy in String.append` |
| Google / OpenMC (plain imperative) | `<Imperative summary>` (or `<area>: <summary>`) | `Fix fission source normalization for empty bank` |
| WebKit | Bug title + Bug URL + reviewer line in body | Follow repo template / `git-webkit` format |

Regardless of prefix convention:
- Keep the **whole subject line** under 50 characters when possible (72 at most), with no trailing period.
- Use imperative mood (`add`, `fix`, `drop`, `remove` — not `added`, `fixes`, `fixing`).
- Say **what changes**, not which file changed; in a commit series, every subject must differ from its neighbors.
- Do not turn a scoped header into a vague one just to meet a length limit.

## Conventional Commits reference

```text
<type>[optional scope][!]: <imperative description>

[optional explanation]

[optional trailer]
```

| Type | Use for |
|---|---|
| `feat` | New behavior |
| `fix` | Bug fix |
| `docs` | Documentation-only changes |
| `style` | Formatting without behavior changes |
| `refactor` | Internal restructuring without a feature or bug fix |
| `perf` | Performance improvement supported by evidence |
| `test` | Tests added or updated |
| `build` | Build or dependency tooling |
| `ci` | CI configuration |
| `chore` | Maintenance not covered above |
| `revert` | Reverting a commit |

A scope is a short noun such as `parser`, `ui`, or `deps`; omit it when it does not improve clarity.

Only add a body when the reason, impact, limitations, or design trade-offs would otherwise be unclear. Describe the problem and its impact before the solution; see [describing and separating changes](describing-and-separating.md). Wrap prose at 72 columns; leave code, paths, commands, URLs, commit references, and trailers unwrapped. Do not claim a test was run unless it was observed.

## Trailers and attribution

Never wrap a trailer across multiple lines, even if it exceeds 72 characters.

| Trailer | When to use | Guardrails |
|---|---|---|
| `BREAKING CHANGE: <impact>` (with `!` in header) | Real, evidenced breaking change | Verify migration impact first; ask if uncertain |
| `Fixes: <12-char-sha> ("<subject>")` | Fixing a bug introduced by a specific earlier commit | Verify the commit in Git history first; use in kernel-style repos or when requested |
| `Closes: <url>` / `Closes #123` / `Link: <url>` | Linking a verified issue, bug report, or discussion | Only when explicitly requested or required by repo policy; never replaces body explanation |
| `Co-authored-by:` / `Co-developed-by:` | Multiple authors collaborated on the commit | Only with real, user-confirmed names/emails; in kernel style, each `Co-developed-by:` requires that author's own `Signed-off-by:` |
| `Reported-by:` / `Suggested-by:` / `Reviewed-by:` / `Tested-by:` | Crediting bug reporters, reviewers, or testers | **Never invent**; include only when explicitly supplied or authorized |
| `Signed-off-by:` | Developer's Certificate of Origin (DCO) | **AI must never add or forge this**; only a human submitter can legally certify origin |
| AI disclosure (e.g., `Assisted-by:`) | Only when requested or required by repo policy | Not universal (even the Linux kernel deprecated mandatory `Assisted-by:` tags); never invent tool/model names; surface repo rules for the user to decide |

Supplying an issue number in conversation alone is not permission to add a `Closes` trailer unless the user asks for it or the repository requires it.

## Illustrative examples

The examples below are illustrative, not claims about any repository.

```text
feat(parser): add CSV header validation
```

```text
fix(cache): drop stale lookup entries

Updating an existing record left the previous value in the lookup cache,
causing later reads in the same process to return obsolete data until
eviction.

Invalidate the cache entry on record update so subsequent reads observe
the new value.

Fixes: 0123456789ab ("feat(cache): add in-memory record lookup cache")
```

```text
feat(api)!: remove v1 endpoints

BREAKING CHANGE: Clients must migrate to the v2 endpoints.
```

```text
[stdlib] Avoid redundant buffer copy in String.append

Appending an ASCII slice reallocated even when spare capacity already
exceeded the combined length. Reuse the existing buffer when uniquely
referenced and capacity suffices.
```

```text
perf(sweep): reuse per-thread scratch buffers via generation stamps

Allocating a fresh segment scratch vector on every ray sweep triggered
frequent heap contention across OpenMP threads and increased wall-clock
time by 14% on 32 cores.

Introduce a generation-stamped scratch buffer per thread: an integer
epoch counter paired with each entry lets the sweep treat entries from
earlier epochs as empty in O(1) time without zeroing the full array.
This design is safe as long as the epoch counter resets the array on
32-bit wraparound.

Key effects on the 1,968-group 3D benchmark (32 physical cores):
- Eliminates per-ray heap allocations inside the inner transport loop.
- Reduces sweep wall-clock time from 41.2 s to 36.1 s (-12.4%).
- Adds 4 MiB of resident memory per OpenMP thread.
```
