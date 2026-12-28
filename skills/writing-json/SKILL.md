---
name: writing-json
description: Sets the JSON formatter (Biome) and the indent and key rules for JSON files. Use when writing, editing, formatting or reviewing a JSON file, such as a config file, a schema or a data file. JS and TS code are in the writing-typescript skill. General rules are in the writing-code skill.
---

# Writing JSON

If a repo has its own JSON conventions (docs/style-guide.md, biome.json), read them first and follow them where they conflict.

## Formatting JSON

- Indent with 4 spaces, never 2 or tabs, even though most tools default to 2.

- Format with Biome (`biome format --write`), and set the indent in its config:

  ```json
  {
      "formatter": { "indentStyle": "space", "indentWidth": 4 }
  }
  ```

- Write JSON files by hand or from code with the same 4-space indent, such as `json.dumps(data, indent=4)` in Python.

## Naming keys

- Write keys in `camelCase`, unless the file follows a schema or tool that sets another case. Stay consistent within one file.
