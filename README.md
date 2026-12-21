# agents

Agent skills, and a framework that tests them by running a real agent against each skill.

## Skills

Each skill is a folder in `skills/` with a `SKILL.md`. The flake exposes `homeModules.default`,
which links every skill into `~/.agents/skills` (Codex) and `~/.claude/skills` (Claude Code,
opencode). The dotfiles repo imports it:

```nix
inputs.agents.url = "github:chetansinghsajwan/agents";
# then add agents.homeModules.default to the Home Manager modules
```

A skill's `tests/` folder is left out of what the module links.

## Evals

An eval case is a TOML file in `skills/<name>/tests/cases/`:

```toml
prompt = "Write the commit message for a change that adds a retry to the HTTP client."

[[assertions]]
type = "matches"
value = '^feat(\([a-z-]+\))?: \S'

[[assertions]]
type = "judge"
value = "The reply is one Conventional Commits message with no explanation around it."
```

For each case the runner builds a fresh folder under `.tmp/evals/`, installs only that skill into
it, writes the case's fixtures, and runs `claude -p` there with the user's own settings, skills
and plugins left out. It then checks the answer and the files the agent left.

Fields: `prompt` (required), `[[fixtures]]` (`path`, `content`), `tools` (default `Skill`, `Read`,
`Write`, `Edit`, `Glob`, `Grep`), `timeout_s` (default 300) and `[[assertions]]`.

| Assertion       | Passes when                                            | Fields          |
| --------------- | ------------------------------------------------------ | --------------- |
| `contains`      | the answer holds the text                              | `value`         |
| `not_contains`  | the answer lacks the text                              | `value`         |
| `matches`       | the regex matches a line of the answer                 | `value`         |
| `file_exists`   | the file is in the workspace                           | `path`          |
| `file_contains` | the file holds the text                                | `path`, `value` |
| `command`       | the shell command exits 0 in the workspace             | `value`         |
| `judge`         | a model with no tools says the answer meets the rubric | `value`         |

## Development

Needs Nix with flakes and the Claude Code CLI (for evals).

```sh
nix develop
task setup
task test                                      # the framework's tests, no model calls
task eval -- --skill writing-commit-messages   # live agent runs, costs tokens
task check                                     # format and lint
```

`task eval` flags: `--skill`, `--case`, `--model` (default `claude-sonnet-5-5`), `--judge-model`
(default: the same as `--model`), `--jobs` and `--list`. Results are saved as
`.tmp/evals/<timestamp>/results.json`, beside each case's workspace.

See `docs/style-guide.md` for the style and `AGENTS.md` for agent guidance.
