# Style guide

The source of truth for style in this repo. General rules live in the author's global agent
instructions; this file holds what is specific to this repo.

## Tooling

Run everything through Taskfile tasks inside the dev shell (`nix develop`): `task setup`,
`task fmt`, `task check`, `task test`, `task scan`, and `task eval` for the skill evals. Hooks and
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
| Python         | ruff format        | ruff, ty           |
| TOML           | taplo              | taplo              |
| YAML           | yamlfmt            | none exists        |

Spelling is checked with typos. Python tests run with pytest. Scans: osv-scanner for
dependencies, gitleaks for secrets, semgrep for SAST. Trivy is not used: the repo has no
containers or IaC.

## Python

- **Rules:** follow the `writing-python` skill: keyword arguments, type hints checked by beartype
  (`beartype_this_package()` in `evals/__init__.py`), Google docstrings with doctest examples,
  relative imports inside the package.
- **Width:** 120 columns, set in `pyproject.toml`.
- **Skill scripts:** the Python under `skills/*/scripts` predates this config. Ruff and ty skip it
  until it is brought into line.
- **Tests of the framework:** `evals/test_<module>.py` beside the module, run by `task test`, with no model calls.

## Skills

- **Layout:** one folder per skill in `skills/<name>/`, with a `SKILL.md`. Follow the
  `writing-skills` skill.
- **Tests:** a skill's evals live in `skills/<name>/tests/cases/<case>.toml`. The flake leaves any
  `tests/` folder out of the skills it links into `~/.agents/skills` and `~/.claude/skills`.
- **Cases:** one behaviour per case. Prefer a deterministic assertion (`contains`, `matches`,
  `file_contains`, `command`) and add a `judge` rubric only for what a regex cannot check.
- **Tools:** an eval agent gets `Skill`, `Read`, `Write`, `Edit`, `Glob` and `Grep`. A case that
  needs `Bash` lists its tools itself, because the agent runs on this machine.

## Nix

- **Indent:** 4 spaces, set by `alejandra.toml`; do not hand-format.
- **Repeated keys:** the `statix` lint `repeated_keys` is off, so dotted paths stay one option per
  line.

## Commits

Conventional Commits, verified by `cog verify` in the commit-msg hook.

## Temp files

Use `.tmp/` in the repo root. It is git-ignored and excluded from the formatters and linters. Eval
runs write their workspaces and `results.json` to `.tmp/evals/<timestamp>/`.
