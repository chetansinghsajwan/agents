---
name: writing-typescript
description: Sets the JavaScript and TypeScript tools (Biome, Bun, tsc) and the naming rules for JS and TS code. Use when writing, editing, naming, testing or reviewing JS or TS code, or setting up a JS or TS repo. General naming, comment and layout rules are in the writing-code skill.
---

# Writing TypeScript

If a repo has its own JS or TS conventions (docs/style-guide.md, biome.json, tsconfig.json), read them first and follow them where they conflict.

## Choosing tools

- Format and lint with Biome (oxlint is an alternative linter), manage packages and run tests with Bun, and check types with tsc, the native Go compiler.

## Choosing case

- Write values and functions in `camelCase`, types in `PascalCase` and constants in `UPPER_SNAKE` or `camelCase`.
- Name files `kebab-case.ts`.

## Writing doc comments

- Use JSDoc.
