---
name: uv
description: Prefer uv when running or writing Python scripts, managing Python dependencies or environments, packaging Python projects, or adding Python commands to other skills. Use for Python-related work; check that uv is available, preserve existing project toolchains, and ask the user before any fallback if uv is missing.
compatibility: Requires uv on PATH for Python-related work unless the user authorizes an alternative.
---

# Python work with uv

Use `uv` as the default for **new** Python work, including instructions and scripts written for other skills. The goal is a coherent workflow, not a blanket replacement of commands in established projects.

## Check availability before proceeding

Run this 3-step gate before any Python-related work:

1. **Check `PATH`:** Verify that `uv` is installed (on a POSIX shell, `command -v uv`).
2. **Stop if missing:** If `uv` is absent, tell the user and **stop the Python-related work** until they install `uv` or explicitly choose a fallback. Do not install it, run `pip` or bare `python`/`venv`, or silently substitute another tool, even when an alternative looks obvious.
3. **Inspect existing tooling first:** If `uv` is available, check the project's current dependency manager, lockfile, build backend, and CI workflow before choosing commands. Never migrate an existing project just to enforce `uv`; follow the project's toolchain or an explicit user choice.

## Choose a workflow

| Situation | Starting point |
|---|---|
| New standalone script, no project dependencies | `uv run --no-project scripts/audit_data.py` |
| Script with ad-hoc dependencies | `uv run --no-project --with httpx scripts/fetch_data.py` |
| Reusable standalone script | Declare PEP 723 inline dependencies; use `uv add --script scripts/fetch_data.py httpx`, then `uv run --no-project scripts/fetch_data.py`. |
| Existing uv-managed project | `uv add httpx` for a requested new dependency, `uv run ...` for commands, `uv sync` for the environment. Check whether syncing or a lockfile update is intended. |
| One-off Python CLI | `uv tool run ruff check .` (or `uvx ruff check .` where `uvx` is available). |
| Explicit virtual environment outside a uv project | `uv venv` and, where appropriate, `uv pip`. Confirm the target before creating a venv: `uv venv` can replace an existing one. |
| Package build | `uv build` uses the project's configured backend. For a **new pure-Python** package, consider `uv_build`; retain the backend of an existing package. |

- For script metadata, locks, Python versions, indexes, and portable shebangs, read [running scripts](references/scripts.md).
- For `uv_build`, package layouts, namespaces, and file inclusion, read [building packages](references/build.md).
- In network-restricted or sandboxed shells, `--with`, `uvx`, and uncached Python downloads fail on cache misses: pass `--offline` when dependencies are already cached locally, or request network access before downloading.

## Apply the preference to other skills

Follow these boundaries when creating or reviewing skills that run Python:

- **Audit the full Python surface:** Check executable examples, bundled scripts, dependency declarations, and stated compatibility.
- **Default new workflows to `uv`:** Show `uv` commands instead of `pip install`, `python script.py`, or `python -m venv`, and declare script dependencies in inline PEP 723 metadata or a project manifest.
- **Require stop-and-ask on missing `uv`:** State that `uv` is required and instruct the agent to stop and ask the user if it is missing, rather than falling back automatically.
- **Respect existing scope and legitimate subcommands:** Do not edit unrelated skills or rewrite established project commands unrequested. `uv run python -m ...`, `uv venv`, and `uv pip` remain valid when a module invocation or explicit environment is needed; this preference is for `uv` as the manager, not a ban on the word `python`.
