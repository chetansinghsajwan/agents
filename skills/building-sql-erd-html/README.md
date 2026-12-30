# building-sql-erd-html

An agent skill that turns one SQL query built from CTEs (a Databricks transform, a SQL Server report query, or similar) into a single interactive HTML page showing its lineage: source tables, CTEs, the output, and how they join.

`SKILL.md` holds the instructions the agent follows. This file describes what the skill does and what the page it produces offers.

## What the skill does

- The agent reads the query and writes one JSON file (`assets/erd.schema.json`): one node per source table and per CTE (merging CTEs that form one logical step), placed in columns by dependency depth, with the kind of every relationship (join, cross join, derive, union), a short business summary per node, and each node's line range in the source.
- `scripts/build.py` checks the JSON against the schema and its cross-references, cuts each node's SQL out of the source by line range and formats it with sqruff. Only its layout and keyword-case rules run, so names, aliases and comments stay as written; a node whose words would change keeps its original text. A blank line goes before every clause and join and between CTE blocks. It handles LF and CRLF files, Python `{placeholder}` blocks in Databricks f-strings, a CTE written without `AS`, and `DECLARE` preludes. The JSON is then embedded in the template's `erd-data` slot.
- `scripts/smoke_test.py` opens the page in headless Chromium (Playwright): script errors, every node shown, no overlapping boxes, collapse and expand, search, SQL links, SQL modes, line numbers, the sidebar and wrap toggles, and a screenshot to look at.
- Each page's JSON is kept next to it (`erd-specs/`), so all pages can be rebuilt after a template change.
- Both scripts run with `uv run` and declare their own dependencies (sqruff, jsonschema, Playwright), so a machine needs only `uv`, plus a one-time Chromium download for the smoke test.

## What the output page offers

Navigation

- Pan by dragging with the left mouse button; scrollbars are hidden.
- Each box lists key and used columns with `PK`/`FK` flags and, where the SQL shows it (casts, typed variables, aggregates), a muted column type.
- Hover a box or a line to highlight it and its neighbours; the join condition shows in a pill at the bottom left.
- Click a box to pin it; click again, click the background or press Esc to unpin.
- Collapse or expand the branch feeding any node with its chevron (all start expanded); a collapsed chevron shows how many nodes it hides.

Search

- Press `/` to search node names, column names and the SQL itself, with fuzzy matching (`custtot` finds `customer_totals`).
- A dropdown lists ranked matches with their type and where they matched (name, columns, SQL); arrow keys or Enter step through them, a click jumps.
- Matches are ringed on the chart (dashed when only the SQL matched) and marked in the SQL preview.

Link chips

- For the pinned or hovered node, every line leading off screen gets a chip with the name of the node at its other end, badged S (source table), C (CTE) or O (output) in the legend colours. Click a chip to jump there.
- Chips stay when the pinned node itself scrolls away, so you can always jump back.

SQL window

- A floating, resizable window on the right shows the syntax-highlighted, formatted SQL of the pinned or hovered node, with a one-line summary of what the step does, line numbers, a Wrap toggle for long lines (on by default, remembered between visits) and a Copy button.
- Three modes: the node's own SQL, the node with its direct parents, or the full runnable query with every upstream CTE (and any `DECLARE` prelude).
- Every source table or CTE after `FROM` or `JOIN` is a colour-coded link that jumps to its node.
- The chart blurs and fades under the window's edge, so nodes look like they slide beneath it.

Look

- No top bar: the chart fills the page. The title, legend and theme toggle live in a left sidebar, collapsed on load and opened with the floating button at the top left, next to the floating search box.
- Light and dark theme, following the OS by default, with a toggle that is remembered. The toggle is in the sidebar.
- Modern card layout with embedded fonts (Inter for the chart, JetBrains Mono for SQL) and inline SVG icons; one self-contained file that works offline.

## Files

| Path                                        | Purpose                                                                             |
| ------------------------------------------- | ----------------------------------------------------------------------------------- |
| `SKILL.md`                                  | Instructions for the agent                                                          |
| `assets/erd.schema.json`                    | The JSON format the agent writes                                                    |
| `assets/example.json`, `assets/example.sql` | A made-up worked example, used as the demo page                                     |
| `assets/template/index.html`                | Page skeleton: markup, the empty `erd-data` slot, links to the CSS and scripts      |
| `assets/template/style.css`                 | All styles, both themes, and `@font-face` rules pointing at `fonts/`                |
| `assets/template/fonts/`                    | Inter and JetBrains Mono (400, 600) as woff2                                        |
| `assets/template/js/data.js`                | Reads the ERD JSON and builds the lookup tables the other scripts use               |
| `assets/template/js/icons.js`               | Inline SVG icons                                                                    |
| `assets/template/js/chart.js`               | Boxes, links, layout, collapsing branches, hover and pin focus                      |
| `assets/template/js/chips.js`               | Chips on links that lead off screen                                                 |
| `assets/template/js/search.js`              | Fuzzy search, results dropdown, keyboard steps                                      |
| `assets/template/js/sql.js`                 | SQL window: highlighting, source links, line numbers, SQL modes                     |
| `assets/template/js/lineage.js`             | Column trace on hover and click, on the chart and in the SQL                        |
| `assets/template/js/controls.js`            | Theme, sidebar, wrap and copy buttons, panning, SQL window resize                   |
| `assets/template/js/main.js`                | Start-up: restores settings and draws the page                                      |
| `scripts/build.py`                          | Validates the JSON, formats the SQL with sqruff, inlines the template into one page |
| `scripts/smoke_test.py`                     | Checks a page in headless Chromium and saves a screenshot                           |

## Changing the template

The template holds no query data. Edit its files, format them, then build the demo and test it before rebuilding real pages:

```bash
biome format --config-path=.config --write skills/building-sql-erd-html/assets   # from the agents repo root, in nix develop
cd skills/building-sql-erd-html
uv run scripts/build.py assets/example.json "${TMPDIR:-/tmp}/erd-example.html" --sql assets/example.sql
uv run scripts/smoke_test.py "${TMPDIR:-/tmp}/erd-example.html" --shot "${TMPDIR:-/tmp}/erd-example.png"
```

Rules learned the hard way:

- The scripts are classic scripts sharing one global scope, inlined in the order `index.html` lists them. Files other than `main.js` only define things and attach listeners; anything that runs at load goes in `main.js`, which comes last, so no `const` is read before it is defined.
- Biome formats the CSS, JS and JSON with the agents repo's `.config/biome.json` (4 spaces, width 100 for CSS and JS). Use `biome format`, not `biome check`: the lint rules misread scripts that share one global scope. Keep `index.html` hand-formatted with 4 spaces.
- Layout stacks each column by the measured `offsetHeight` of every box, so wrapped titles never overlap. Do not go back to estimated heights.
- Keep it spacious: 260px cards, 150px column gap, 34px between cards, 26px field rows.
- Fonts are embedded as base64 woff2 by `build.py`: Inter for the UI and node columns, JetBrains Mono only for the SQL window, with ligatures off so `!=` does not show as an arrow-like glyph. Add no CDN or icon font; icons are inline SVG.
- The canvas has 64px top padding for the floating search and sidebar button, and the scroll maths uses the same 64.
- All colours are CSS variables in `:root` and `[data-theme=dark]`; restyle there, not in the JS.
- The Direct parents and All parents views order CTEs by column, so columns must follow dependency depth.
- `aliasScopes()` gives each FROM/JOIN source a colour slot (`--a0` to `--a5`) per top-level statement, a CTE or the final SELECT, found by lines at column 0. Its alias, or its name when it has none, is wrapped as `.al` with a `data-al` key, and hovering one marks every use and its lines `.hot`. It relies on sqruff's layout: CTE headers at column 0, bodies indented.
- `js/lineage.js` traces a column: it builds the lineage from each field's `from`, lights the `.f` rows (`.lin`, `.me`, `.pin`) and the SQL words `highlight()` wraps as `.w` (`data-k` for `alias.column`, `data-s` for a bare word in statement `s`). `relight()` in `sql.js` puts the alias and column pins back after each render. Link paths take no pointer events.
- `numberLines()` splits the highlighted SQL per line and closes and reopens tags that span a break, so wrapped lines keep one number.
- Settings saved in `localStorage`: `erd-theme`, `erd-dw` (SQL window width) and `erd-wrap`.

## Limits

- The page is a snapshot of the query; regenerate it when the SQL changes.
- `CROSS APPLY` sources and comma-separated `FROM a, b` tables are linked only when they are written after `FROM` or `JOIN`.
- sqruff leaves SQL it cannot parse as written.
- `/* */` block comments are not coloured as comments in the SQL window.
