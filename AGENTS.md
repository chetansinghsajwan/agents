# AGENTS.md

Guidance for AI coding agents working in this repository.

## What this is

The author's agent skills (`skills/`) and a Python framework (`evals/`) that tests them by running
a real agent against each skill. A Nix flake links the skills into `~/.agents/skills` and
`~/.claude/skills` through a Home Manager module that the dotfiles repo imports.

## Layout

- `skills/<name>/` — one skill: `SKILL.md`, optional `references/`, `scripts/`, `assets/`, and
  `tests/cases/*.toml` for its evals.
- `evals/` — the eval framework (`case`, `discover`, `workspace`, `agent`, `checks`, `judge`,
  `static`, `provenance`, `history`, `runner`, `report`, `logs`, `log_format`, `cli`). Run it with `task eval`.
- `flake.nix` — the Home Manager module (`homeModules.default`, which skips `tests/` folders) and
  the dev shell.
- `Taskfile.yml`, `.config/hk.pkl` — tasks, formatters, linters and git hooks.
- `docs/style-guide.md` — the style and tooling rules, the source of truth for style.
- `.github/workflows/ci.yml` — CI: check and test, and scan.

## Commands

Run inside `nix develop`.

- `task setup` — install the Python dependencies and the git hooks.
- `task fmt` / `task check` — format, then check formatting, lint and types.
- `task test` — the framework's tests.
- `task eval -- --skill <name>` — run the evals against a live agent. It costs tokens, so run the
  cases that cover your change, not everything.
- `task db-start` / `task db-stop` — the local Postgres that stores the eval history.
- `task scan` — dependency, secret and SAST scans.

## Conventions

- Follow `docs/style-guide.md`, and the `writing-python`, `writing-code` and `writing-skills`
  skills.
- A new skill behaviour gets an eval case in the skill's `tests/cases/`. A change to `evals/` gets
  a `test_<module>.py` beside it.
- Never edit a skill's `tests/` folder into the skill's runtime files: the flake drops it from the
  installed skill, so the skill must work without it.
- Keep local agent notes out of the repo (see the global instructions); `.tmp/` is for temp files.
