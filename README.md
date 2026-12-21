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

`task eval` flags: `--skill`, `--case`, `--log` (the lowest log level, same as `LOG_LEVEL`, which it overrides), `--model` (default `claude-sonnet-5-5`), `--judge-model`
(default: the same as `--model`), `--jobs`, `--usd-inr`, `--list` and `--dry-run`. A dry run builds each workspace and validates the assertions (such as regexes) without calling the agent or the judge, so it costs nothing. Results are saved as
`.tmp/evals/<timestamp>/results.json`, beside each case's workspace.

Logs go to standard output, and each step is logged before it runs, so you see what a slow case is
doing. Set `--log` or `LOG_LEVEL` (`debug`, `info`, `warn`, `error`; default `info`) and `LOG_FORMAT` (`text` or
`json`; default `text`). The text format is coloured on a terminal, unless `NO_COLOR` is set, and
`FORCE_COLOR` colours it anywhere.

Costs print as tokens, dollars and rupees. The USD to INR rate is fetched from frankfurter.dev (European
Central Bank reference rates) when a run starts, and the report names the rate and its date. Pass
`--usd-inr` or set `USD_INR` to use your own, or when you are offline. A dry run needs no rate.

See `docs/style-guide.md` for the style and `AGENTS.md` for agent guidance.
