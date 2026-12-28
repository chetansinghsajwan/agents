---
name: writing-yaml
description: Sets the YAML formatter (yamlfmt) and the indent rules for YAML files. Use when writing, editing, formatting or reviewing a YAML file, such as a Taskfile, a compose file or a config file. GitHub Actions workflows are in the writing-ci-cd-pipelines skill. General rules are in the writing-code skill.
---

# Writing YAML

If a repo has its own YAML conventions (docs/style-guide.md, .yamlfmt), read them first and follow them where they conflict.

## Choosing YAML

- Use YAML only when a tool requires it, such as a Taskfile or a GitHub Actions workflow. Write other config files in TOML.

## Formatting YAML

- Indent with 2 spaces, never 4 or tabs. Deeper YAML indents are easy to misalign, and a misaligned line changes the meaning without an error.
- Indent list items under their parent key by the same 2 spaces.
- Format with yamlfmt (`yamlfmt <files>`), which indents with 2 spaces by default.

## Naming keys

- Write keys in `snake_case`, unless the tool sets another case. Stay consistent within one file.
