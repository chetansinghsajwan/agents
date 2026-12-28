---
name: writing-code
description: Writes, changes, structures and reviews code and the tooling of a repo, and chooses names in them. Use when writing or editing code, adding doc comments, setting indentation, deciding where code or files go, designing which layer owns a responsibility, naming or renaming variables, functions, types, modules, files, CLI flags, config keys or Taskfile tasks, or when creating a repo, adding or changing its editorconfig, style guide, Taskfile, git hooks, formatters, linters, vulnerability scanners, .envrc, config files or generated code, choosing a tool for a language, or reviewing or auditing a repo. Language-specific rules are in the writing-python, writing-rust, writing-typescript, writing-nix, writing-sql, writing-json and writing-yaml skills. The dev env is in managing-dev-environments, pipelines in writing-ci-cd-pipelines.
---

# Writing Code

A repo's own conventions and `docs/style-guide.md` win over this skill. Read them first and match what is already there, including its comment style and its vocabulary.

## Writing comments

- Add a doc comment, or a line comment if the language has no doc comments, to every function, type and module, public or private, and to non-obvious constants.
- Use the language's own doc comment convention (see the language skill). Never invent one.
- Say in a doc comment what the item is for and why it exists, in simple language, never what each line does.
- Explain why in a line comment, never what, so it does not restate the code.
- Never write decorative banners or section dividers (`// ── Section ────`). Split the file instead.
- Prefer line comments over block comments.
- Put a blank line between members that each carry a doc comment or attributes (struct fields, enum variants, trait items), and between the logical steps of a function body (setup, the work, the result). A formatter keeps lines tidy but does not add this spacing, so the reader would otherwise get packed blocks.
- Group related constants, such as a tool's exit codes, in one type (an enum or a struct with associated constants), never as loose `const`s.
- Put per-language specifics in `docs/style-guide.md`. This skill holds only the general rules.

## Laying out files

- Arrange code by intention and domain, not by size. Give each concern its own file, even when it is a short piece of code. For example, put a tool's actions in one file and their default keys in another.
- Name a file with one or two words for its concern, such as `binds.rs` for the default bindings. Names inside the file can be fuller (`DefaultBinding`).
- Separate logical units with one blank line: top-level blocks, functions, steps, jobs. Put a comment directly above what it describes, with the blank line above the comment, not between them.

## Indenting code

- Indent with 4 spaces in every language and file type, even where the language or industry default differs, such as JSON, JS, TS and CSS.
- Indent YAML with 2 spaces, because deeper YAML indents are easy to misalign.
- Set both in editorconfig (`indent_size = 4` under `[*]`, `indent_size = 2` under `[*.{yml,yaml}]`) and in each formatter's config.
- Keep the output of a formatter that cannot set the indent, such as alejandra or gofmt.

## Configuring a repo

- Follow the repo's own conventions in a repo the user does not own.
- Run every dev tool inside the repo's dev env, including in CI/CD, and keep one dev env manager per repo.
- Treat a repo with one language and no CI/CD pipeline as small. It needs only the dev env, editorconfig, a formatter and a Taskfile with `fmt`. Apply every rule in this section and the next three to any other repo.
- Add editorconfig.
- Add `docs/style-guide.md` specifying the style. It is the source of truth for style, and the repo's own AGENTS.md links to it.
- Add a formatter and a linter for every language used in the repo. If no good linter exists for a language, record that in `docs/style-guide.md`.
- Add the required kinds of vulnerability scanner (see "Choosing tools").
- Add `.tmp` to `.gitignore` and to the formatter and linter excludes.
- Add a `.envrc` to load the environment, and a `.envrc.sample` that lists every variable with a safe placeholder value.
- Add `.envrc.local` to `.gitignore`, and source it from `.envrc` for machine-local overrides.
- Keep tool config files in a `.config` directory at the repo root, not loose in the root, when the tool allows a custom path.
- Write config files in TOML.
- Generate code with a task, and add a task that regenerates and fails on a diff. Run it from `check`, so stale generated files fail CI.
- Use YAML only when a tool requires it, such as a Taskfile or a GitHub Actions workflow. Never choose it otherwise.

## Writing the Taskfile

- Add a Taskfile, and make bare `task` list the available tasks (a `default` task that runs `task --list`).
- Use these names, so `task <name>` works the same in every repo:
  - `setup`: install dependencies and prepare the repo. It does not install the dev env manager itself.
  - `fmt`: format the code.
  - `test`: run the tests.
  - `scan`: run the vulnerability scanners.
  - `check`: run the fmt check and every linter. Pre-commit and CI call it.
- Make `setup`, `fmt`, `check` and `test` mandatory when the repo has code. Make `scan` mandatory when it has dependencies. Add other tasks for any other repeatable action.
- Run the tasks inside the dev env.

## Setting up git hooks

- Make hooks and CI call Taskfile tasks, never the raw tools, so there is one source of truth. CI runs `check`, `test` and `scan`.
- Run `fmt` and `check` in pre-commit, never `test` or `scan`.
- Verify Conventional Commits in commit-msg.
- Run `test` and `scan` in pre-push, only when pushing the main branch.

## Choosing tools

- Prefer tools written in Rust or Go. Fall back to others only when no Rust or Go tool does the job, for example bats, shellcheck and semgrep.
- Task runner: Taskfile.dev.
- Git hooks and formatter runner: hk, so `task fmt` is one command for every language.
- Spell check: typos.
- Commit messages: Conventional Commits, written with the writing-commit-messages skill and verified by cocogitto (`cog verify`). Cocogitto also generates changelogs.
- Vulnerability scanners: osv-scanner for dependencies, gitleaks for secrets, semgrep for SAST, trivy for containers and IaC.
- Per language (Python, Rust and Nix tools are in the writing-python, writing-rust and writing-nix skills):
  - GitHub Actions: actionlint for syntax, zizmor (`--offline`) for security.
  - JS, TS: Biome for format and lint (oxlint is an alternative linter), Bun for packages and tests, tsc, the native Go compiler, for type checks. See the writing-typescript skill.
  - JSON: Biome to format. See the writing-json skill.
  - Markdown: `rumdl fmt` then dprint to format (rumdl fixes structure, dprint sets the layout), rumdl to lint.
  - Shell: shfmt to format, shellcheck to lint, bats for tests.
  - TOML: taplo to format and lint.
  - YAML: yamlfmt to format. No linter. See the writing-yaml skill.

## Reviewing a repo

Run it when a repo is first set up and when asked for a review or audit. Do not run it on every small change.

Report findings as numbered points and fix nothing without asking. Check that:

1. The repo follows every rule in "Configuring a repo", "Writing the Taskfile" and "Setting up git hooks".
2. The dev env passes the managing-dev-environments review, and no dev tool exists for a language the repo does not use.
3. The pipeline passes the writing-ci-cd-pipelines review.
4. Lockfiles such as `flake.lock` are committed.
5. Every tool matches "Choosing tools", or the style guide records why not.

## Controlling flow

- Return early instead of using `else`. When a branch ends the function (`return`, `?`, `continue`), put the rest after it, not in an `else` block, which removes indentation and nesting.
- Never treat an invalid or missing input as success. An empty command or an unset setting returns an error the user sees, not an `Ok` that does nothing.
- Never guess a default for what the user must choose (no `vi` when `$EDITOR` is unset). Fail with a message that names the setting.
- Give a tuple or a destructured result its type when the types are not obvious from the line (`let (list, preview): (Rect, Option<Rect>) = ...`), so the reader needs no editor hints.
- Keep one function for one step. Merge a thin wrapper that only forwards (`draw` called only by `render`).
- Put helpers with no tie to a tool's own state (text sniffing, quoting, opening a file) in the shared utils, not in the tool's app file.

## Designing layers and types

- Ask the user which layer or module owns a responsibility when it is unclear, rather than defaulting to the caller.
- Keep one shared component. Never duplicate logic or renderers across tools, and put derived behaviour in the shared layer.
- Give a meaning its own type. A bare `bool`, or a tuple of like types, in a public type, a variant or a return value says nothing at the call site.
- Turn a fact with two states into an enum (`ItemKind::File` or `Folder`, not `is_dir: bool`).
- Turn a pair or more into a struct with named fields (`Move { from, to }`, not `(PathBuf, PathBuf)`). Use named fields in a variant with two or more fields too (`Created { path, kind }`). A private local flag may stay a `bool`.
- Put the type where the fact is made. If `create` knows whether it made a file or a folder, it returns the enum itself, so callers never convert a `bool` into it. Re-export the type for hosts and update any mirror of it in a host.
- Never fail silently. Return the error, panic with the reason when it is a mistake in the code, or at least log it and show the user. This covers `let _ = fallible()`, `.ok()`, `unwrap_or_default()` on a failed read, `Err(_) => {}`, and a `continue` or early `return` on a value the user gave.
- Log a fallback to a default, and show the user a message when the user caused it.
- Treat a missing optional file as no error and an unreadable file as an error. Never treat a failed read as empty and then save over it.
- Ignore an error only in cleanup, closed channels and terminal restore, and say so in a comment.

## Naming code

### Naming principles

- Say what the thing is or does, not how it works. Avoid vague words such as `data`, `info`, `util`, `helper`, `manager`, `handle`, `process` and `thing`.
- Use `i` or `x` only for a loop index or a closure of at most three lines. Give a public or wide-scope item a full descriptive name.
- Use nouns for values and types, verbs for functions and commands, and `is_`, `has_`, `can_` or `should_` for booleans. Name booleans positively (`is_enabled`, not `is_not_disabled`).
- End a count in `_count`, a size in `_size`, a length in `_len`, and a position in `_index` or `_offset`: `page_row_count`, not `page`, and `step_size`, not `step`. A bare noun leaves the reader to guess whether it is a count, a size or a thing.
- Name a function that moves, changes or runs something with a verb phrase and its target: `move_to_top`, `scroll_down`, `select_tab`, not `top`, `down` or `goto`. A bare noun or adjective (`top`, `next`, `up`) reads as a value, not as something that acts.
- Add the noun that fixes the meaning when naming a value with a word that is also a verb (`step`, `page`, `list`, `set`, `open`, `close`): `step_size`, `page_row_count`, `tab_open`.
- Name the members of a family the same way: `move_to_top` and `move_to_bottom`, `tab_open` and `tab_close`, `with_suspended` and `with_overlay`.
- Start the name of a method the framework calls when something happens with `on_`, and name it for the event (`on_event`, `on_tick`, `on_keypress`). Name methods you call yourself with verbs (`run_action`).
- Never call a variant, constant or type `None`, `Some`, `Ok`, `Err`, `Result` or `Error` unless it is that one, so it does not shadow the language.
- Pick one of `get`, `fetch` or `load` and use it everywhere. Keep the same pair for opposites: `add`/`remove`, `start`/`stop`, `open`/`close`.
- Give each word one meaning: never use `Open` for both "keep the popup open" and "open this file", and never give one concept four type names across crates.
- Put the unit or type in the name when the type cannot carry it: `timeout_ms`, `size_bytes`, `path` vs `name`. Prefer a newtype when the language supports it.
- Use no abbreviations except universal ones (`id`, `url`, `http`, `ctx`, `err`) or ones already used across the repo.
- Never repeat the type or the module in the name (`user.user_name`, `config::ConfigStruct`, `IFoo`, `strName`).
- Never encode the implementation in the name: `users`, not `user_list`, and `cache`, not `hash_map_cache`.
- Make the name say so when a function does two things or has a side effect, or split the function.
- Avoid a one-letter name or a common word in a wide scope, because it is hard to grep.

### Choosing case by language

Case rules for each language are in its skill: writing-python, writing-rust, writing-typescript, writing-nix. For shell:

| Language | Values, functions | Types | Constants                                   | Files           |
| -------- | ----------------- | ----- | ------------------------------------------- | --------------- |
| Shell    | `snake_case`      | n/a   | `UPPER_SNAKE` (exported env: `UPPER_SNAKE`) | `kebab-case.sh` |

- Write CLI flags as `--kebab-case`, long form first, with a short form only for the most common flags.
- Match the format's own convention for config keys (TOML and YAML `snake_case` or `kebab-case`, JSON `camelCase`), and stay consistent within one file.
- Use the standard names for Taskfile tasks (`setup`, `fmt`, `lint`, `test`, `scan`, `check`), then `kebab-case` verbs for the rest.
- Write git branches as `type/short-kebab-description`, with the same types as Conventional Commits.

### Choosing a name

1. State what the thing is or does in one plain sentence.
2. Take the key noun or verb from it. That is the name.
3. Search the repo for the same concept under another name and reuse it.
4. If it needs "and" or "or", split the thing.
5. If no good name comes, the design is unclear. Fix that first.

### Renaming

1. Find every usage: code, docs, tests, config, scripts, generated files, and strings that build the name dynamically.
2. Use the language server or a structural tool where one exists, not a blind find-and-replace.
3. Rename in its own commit, with no behavior change, so the diff is easy to review.
4. For public APIs or user-facing flags and keys, keep the old name as a deprecated alias and say so in the changelog, or mark the commit as breaking.
5. Run `task check` afterward.

### Reviewing names

Check each name against every rule under "Naming principles" and "Choosing case by language" (or the language skill), and against the repo's existing word for the same concept. Report one finding per line as `<name>: <rule broken>. Fix: <new name>.`
