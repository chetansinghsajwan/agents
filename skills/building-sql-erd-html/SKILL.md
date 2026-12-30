---
name: building-sql-erd-html
description: Builds a self-contained interactive HTML ERD (entity relationship and lineage chart) from a SQL query with CTEs, such as a Databricks transform or a SQL Server report query. Use when asked for an ERD, lineage diagram or join diagram of a SQL file, query or CTE chain, as HTML.
---

# Building a SQL ERD in HTML

Write one JSON file that describes the query. The scripts do the rest: they cut and format the SQL, embed it in a fixed page template and test the page.

| File                                        | Role                                                                                                               |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `assets/erd.schema.json`                    | The JSON format. Read it before writing.                                                                           |
| `assets/example.json`, `assets/example.sql` | A small worked example of a JSON file and the query it describes.                                                  |
| `assets/template/`                          | The page source (HTML, CSS, JS, fonts). `build.py` inlines it into one file. Do not read or edit it for one query. |
| `scripts/build.py`                          | Checks the JSON, formats each node's SQL with sqruff and writes the page.                                          |
| `scripts/smoke_test.py`                     | Opens the page in headless Chromium, checks it and saves a screenshot.                                             |

The scripts need only `uv`: it installs sqruff, jsonschema and Playwright on first run.

## Building and testing the page

1. Read the whole SQL file, `assets/erd.schema.json` and `assets/example.json`.
2. Write `<out dir>/erd-specs/<name>.json` following the schema, indented with 4 spaces like `example.json`. Keeping it next to the page lets the page be rebuilt after a template change. The modelling rules are below.
3. Build the page, then test it:

```bash
S=~/.agents/skills/building-sql-erd-html/scripts
uv run $S/build.py "<out dir>/erd-specs/<name>.json" "<out dir>/<name>_erd.html" --sql query.sql
uv run $S/smoke_test.py "<out dir>/<name>_erd.html" --shot "$CLAUDE_JOB_DIR/tmp/<name>.png"
```

4. Fix every `ERROR`, then look at the screenshot. A `WARN source links missing` line means a relation's source is not a linked name in the SQL of the node that reads it: check the node ids against the names in the SQL.
5. On the first run on a machine, the smoke test may ask you to run `uv run --with playwright==1.66.1 playwright install chromium`. Where that browser cannot start (NixOS), put a Chromium on `PATH`, for example with `nix shell nixpkgs#chromium`.

## Modelling the query

- Make one `src` node per source table and one `mid` node per CTE, and make the final `SELECT` the `out` node. Merge CTEs that form one logical step, such as a filter CTE and the CTE that reads it. A merged node's `lines` must be one span, so merge only CTEs that sit next to each other.
- Give a CTE node its CTE name as id, so references in the SQL link to it. Give a merged node the name of the CTE that other nodes read. Give a source node the last part of its table name (`shop.orders` gives `orders`). Name the output node `out`.
- Set `lines` to the node's first and last line in the source file, including any comment above it. Leave `DECLARE` and other leading statements out of every node and copy them into `prelude`.
- Put the sources in `col` 0, then one column per depth of the dependency chain, and give every column a heading in `heads`. The Direct parents and All parents views assume columns follow dependency depth.
- List as fields only the columns a node keys on, joins on, filters on, groups by or passes to the output, not every column. The `out` node is the exception: list every column it outputs, in `SELECT` order, since that is the result the chart explains. Flag a node's primary key `PK` and a column that joins to another node's key `FK`. Set `type` only when the SQL proves it: a `CAST` or `CONVERT` target, a typed variable it is compared with, `COUNT`, a date function, a string literal or concatenation, or a type passed down from a parent column. Never guess a source table's types.
- Give each field that comes from a parent a `from` list of the fields it is made from, as `node.field`, such as `["client.client_code"]` for `cl.client_code AS id`. Each entry must be a listed field of an upstream node, so list a column on every node it passes through. Leave `from` out for source columns, literals and columns a node makes from nothing upstream. Hovering a field on the page traces it through these links, both ways.
- Point each relation from the node that is read to the node that reads it. Use `join` for any join, with the keys in `on`, `cross` for a cross join, `derive` for a filter, aggregate or driving table, and `union` for a set operation.
- Write `desc` as one or two plain sentences per node, sources included. Say what the step does in business terms, such as what it keeps, joins or sums, and why. Do not restate the SQL.

## Saving and reporting the page

- Save the page where the user asks. Otherwise save it in the agent files folder named in `AGENTS.local.md`, not in the repo.
- Tell the user the page is a snapshot of the SQL, to be rebuilt when the query changes.
- Report SQL problems you notice, such as a join whose columns are never used. Do not fix the source.
- To change how every page looks or behaves, follow "Changing the template" in `README.md`.
