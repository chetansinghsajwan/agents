---
name: writing-nix
description: Sets the Nix tools (alejandra, statix, deadnix, nix flake check) and the naming rules for Nix code. Use when writing, editing, naming or reviewing Nix code or a flake. Dev env manager choice, the tool list and the lockfile are in the managing-dev-environments skill. General naming, comment and layout rules are in the writing-code skill.
---

# Writing Nix

If a repo has its own Nix conventions (docs/style-guide.md), read them first and follow them where they conflict.

## Choosing tools

- Use flakes, format with alejandra, lint with statix and deadnix, and test with `nix flake check`.

## Choosing case

- Write values, functions and constants in `camelCase`.
- Name files `kebab-case.nix`.
