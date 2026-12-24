# agents

Agent skills, tested by [whetstone](https://github.com/chetansinghsajwan/whetstone), which runs a real agent against each skill.

## Skills

Each skill is a folder in `skills/` with a `SKILL.md`. The flake exposes `homeModules.default`,
which links every skill into `~/.agents/skills` (Codex) and `~/.claude/skills` (Claude Code,
opencode). The dotfiles repo imports it:

```nix
inputs.agents.url = "github:chetansinghsajwan/agents";
# then add agents.homeModules.default to the Home Manager modules
```

A skill's `tests/` folder is left out of what the module links.

## Tests

A test case is a TOML file in `skills/<name>/tests/cases/`:

```toml
prompt = "Write the commit message for a change that adds a retry to the HTTP client."

[[assertions]]
type = "matches"
value = '^feat(\([a-z-]+\))?: \S'

[[assertions]]
type = "judge"
value = "The reply is one Conventional Commits message with no explanation around it."
```

For each case whetstone builds a fresh workspace, installs only that skill into
it, writes the case's fixtures, and runs `claude -p` there with the user's own settings, skills
and plugins left out. It then checks the answer and the files the agent left.

Fields: `prompt` (required), `[[fixtures]]` (`path`, `content`), `tools` (default `Skill`, `Read`,
`Write`, `Edit`, `Glob`, `Grep`), `timeout_s` (default 300) and `[[assertions]]`.

| Assertion          | Passes when                                                      | Fields                                  |
| ------------------ | ---------------------------------------------------------------- | --------------------------------------- |
| `contains`         | the answer holds the text                                        | `value`                                 |
| `not_contains`     | the answer lacks the text                                        | `value`                                 |
| `matches`          | the regex matches a line of the answer                           | `value`                                 |
| `file_exists`      | the file is in the workspace                                     | `path`                                  |
| `file_contains`    | the file holds the text                                          | `path`, `value`                         |
| `command`          | the shell command exits 0 in the workspace                       | `value`                                 |
| `judge`            | a model with no tools says the answer meets the rubric           | `value`                                 |
| `skill_loaded`     | the agent loaded the skill                                       | `value` (default: the skill under test) |
| `skill_not_loaded` | the agent did not load the skill                                 | `value` (default: the skill under test) |
| `tool_used`        | the agent called the tool                                        | `value`                                 |
| `tool_order`       | the agent called the tools in this order, others between allowed | `value`, comma-separated                |

A trigger test is an ordinary case with a `skill_loaded` assertion (a prompt the skill should serve) or a
`skill_not_loaded` assertion (a near-miss that shares keywords but needs something else). It lives in the same
`tests/cases/` folder as the other cases.

Whetstone runs each case once, checks the answer and the files the agent left, and keeps the result so
skills can be compared over time. See the whetstone repo for the runner, the server and the cost report.
Testing agents (not skills) will be added when agents are added to this repo.

## Development

Needs Nix with flakes and the Claude Code CLI (for the live runs).

```sh
nix develop
task setup
task test                                      # check the cases parse, no model calls
task eval -- --skill writing-commit-messages   # live agent runs, costs tokens
task check                                     # format and lint
```

`task eval` passes its flags to `whetstone run`: `--skill`, `--case`, `--model`, `--judge-model`, `--jobs`,
`--usd-inr`, `--list` and `--dry-run`. Set `WHETSTONE_SERVER` and `WHETSTONE_TOKEN` to upload the run;
saved runs wait in whetstone's outbox until `whetstone push`.

See `docs/style-guide.md` for the style and `AGENTS.md` for agent guidance.
