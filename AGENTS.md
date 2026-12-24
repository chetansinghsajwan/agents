# AGENTS.md

Guidance for AI coding agents working in this repository.

## What this is

The author's agent skills (`skills/`), tested by whetstone (a separate repo and CLI) that runs a
real agent against each skill. A Nix flake links the skills into `~/.agents/skills` and
`~/.claude/skills` through a Home Manager module that the dotfiles repo imports.

## Layout

- `skills/<name>/` — one skill: `SKILL.md`, optional `references/`, `scripts/`, `assets/`, and
  `tests/cases/*.toml` for its whetstone test cases.
- `flake.nix` — the Home Manager module (`homeModules.default`, which skips `tests/` folders) and
  the dev shell, which carries the `whetstone` CLI.
- `Taskfile.yml`, `.config/hk.pkl` — tasks, formatters, linters and git hooks.
- `docs/style-guide.md` — the style and tooling rules, the source of truth for style.
- `.github/workflows/ci.yml` — CI: check and test, and scan.

## Commands

Run inside `nix develop`.

- `task setup` — install the git hooks.
- `task fmt` / `task check` — format, then check formatting, lint and types.
- `task test` — check the test cases parse and their assertions are valid, with no model calls.
- `task eval -- --skill <name>` — run `whetstone run` against a live agent. It costs tokens, so run the
  cases that cover your change, not everything.
- `task scan` — dependency, secret and SAST scans.

## Conventions

- Follow `docs/style-guide.md`, and the `writing-code` and `writing-skills` skills.
- A new skill behaviour gets a test case in the skill's `tests/cases/`. Changes to the runner belong
  in the whetstone repo.
- Never edit a skill's `tests/` folder into the skill's runtime files: the flake drops it from the
  installed skill, so the skill must work without it.
- Keep local agent notes out of the repo (see the global instructions); `.tmp/` is for temp files.
