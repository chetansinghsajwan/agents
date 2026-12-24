# Style guide

The source of truth for style in this repo. General rules live in the author's global agent
instructions; this file holds what is specific to this repo.

## Tooling

Run everything through Taskfile tasks inside the dev shell (`nix develop`): `task setup`,
`task fmt`, `task check`, `task test`, `task scan`, and `task eval` for the skill tests (whetstone). Hooks and
CI call these tasks, never the raw tools.

hk (`.config/hk.pkl`) runs the formatters, the linters and the git hooks: `task fmt` is
`hk fix --all`, `task check` is `hk check --all`, and the pre-commit and commit-msg hooks run the
same steps on the staged files. The pre-push hook runs `task test` and `task scan`, and only when
pushing main. `task eval` is in no hook and not in CI: it needs a live agent and costs tokens.

| Language       | Format             | Lint               |
| -------------- | ------------------ | ------------------ |
| GitHub Actions | yamlfmt            | actionlint, zizmor |
| JSON           | biome              | biome              |
| Markdown       | rumdl fmt + dprint | rumdl              |
| Nix            | alejandra          | statix, deadnix    |
| TOML           | taplo              | taplo              |
| YAML           | yamlfmt            | none exists        |

Spelling is checked with typos. Scans: gitleaks for secrets, semgrep for SAST. The repo has no lockfile, so
osv-scanner is not run. Trivy is not used: the repo has no
containers or IaC.

## Python

The Python under `skills/*/scripts` predates any config. The repo has no Python formatter, linter or
type checker until that code is brought into line.

## Skills

- **Layout:** one folder per skill in `skills/<name>/`, with a `SKILL.md`. Follow the
  `writing-skills` skill.
- **Tests:** a skill's test cases live in `skills/<name>/tests/cases/<case>.toml`. The flake leaves any
  `tests/` folder out of the skills it links into `~/.agents/skills` and `~/.claude/skills`.
- **Cases:** one behaviour per case. Prefer a deterministic assertion (`contains`, `matches`,
  `file_contains`, `command`) and add a `judge` rubric only for what a regex cannot check.
- **Tools:** a test agent gets `Skill`, `Read`, `Write`, `Edit`, `Glob` and `Grep`. A case that
  needs `Bash` lists its tools itself, because the agent runs on this machine.

## Nix

- **Indent:** 4 spaces, set by `.config/alejandra.toml`; do not hand-format.
- **Repeated keys:** the `statix` lint `repeated_keys` is off, so dotted paths stay one option per
  line.

## Commits

Conventional Commits, verified by `cog verify` in the commit-msg hook.

## Temp files

Use `.tmp/` in the repo root. It is git-ignored and excluded from the formatters and linters.
