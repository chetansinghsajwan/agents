#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["sqruff==0.44.0", "jsonschema>=4"]
# ///
"""Build a standalone ERD page from an ERD JSON file and its SQL source.

usage: uv run scripts/build.py ERD.json OUT.html [--sql QUERY.sql] [--template INDEX.html]

ERD.json follows assets/erd.schema.json. Every node with "lines" gets its SQL cut from QUERY.sql,
formatted with sqruff (layout rules only, so names and comments stay as written) and stored as "sql".
The result is embedded in the template's <script id="erd-data"> slot. A node may give "sql" directly.
The template (assets/template/index.html) links its CSS, JS and fonts; they are inlined into one file.
"""
import base64
import os
import sys

if os.environ.pop("PYTHONPATH", None) is not None:  # a foreign PYTHONPATH (devbox, nix) shadows uv's packages
    os.execv(sys.executable, [sys.executable, *sys.argv])

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SLOT = re.compile(r'(<script id="erd-data" type="application/json">)(.*?)(</script>)', re.S)
SQRUFF_CONFIG = """[sqruff]
dialect = {dialect}
rules = layout,capitalisation.keywords
max_line_length = 100

[sqruff:indentation]
indent_unit = space
tab_space_size = 4
# keep join keys on the ON line, with AND/OR lines at the ON indent
indented_on_contents = False

[sqruff:rules:capitalisation.keywords]
capitalisation_policy = upper
"""
# a blank line before each clause, so the preview reads in blocks
CLAUSE = re.compile(
    r"^\s*(FROM|((NATURAL|LEFT|RIGHT|FULL|INNER|CROSS|SEMI|ANTI|OUTER)\s+)*JOIN|CROSS APPLY|OUTER APPLY"
    r"|WHERE|GROUP BY|HAVING|QUALIFY|WINDOW|ORDER BY|LIMIT|UNION( ALL)?|EXCEPT|INTERSECT)(\s|$)",
    re.I,
)
SET_OP = re.compile(r"^\s*(UNION( ALL)?|EXCEPT|INTERSECT)\s*$", re.I)


def validate(data: dict) -> list[str]:
    schema = json.loads((ROOT / "assets" / "erd.schema.json").read_text())
    errors = [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}"
              for e in jsonschema.Draft202012Validator(schema).iter_errors(data)]
    if errors:
        return errors
    ids = [n["id"] for n in data["nodes"]]
    errors += [f"duplicate node id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for n in data["nodes"]:
        if n["col"] >= len(data["heads"]):
            errors.append(f"{n['id']}: column {n['col']} has no heading")
        if n["kind"] != "src" and not (n.get("lines") or n.get("sql")):
            errors.append(f"{n['id']}: needs lines or sql")
        if n.get("lines") and n["lines"][0] > n["lines"][1]:
            errors.append(f"{n['id']}: lines run backwards")
    for r in data["relations"]:
        errors += [f"relation {r['from']} -> {r['to']}: unknown id {x}" for x in (r["from"], r["to"]) if x not in ids]
    # a field's from names a field of a node upstream of it
    fields = {f"{n['id']}.{f['name']}" for n in data["nodes"] for f in n.get("fields", [])}
    parents: dict[str, set[str]] = {}
    for r in data["relations"]:
        parents.setdefault(r["to"], set()).add(r["from"])

    def upstream(i: str, seen: set[str]) -> set[str]:
        for p in parents.get(i, set()) - seen:
            seen.add(p)
            upstream(p, seen)
        return seen

    for n in data["nodes"]:
        ups = upstream(n["id"], set())
        for f in n.get("fields", []):
            for ref in f.get("from", []):
                if ref not in fields:
                    errors.append(f"{n['id']}.{f['name']}: from {ref} is not a field")
                elif ref.split(".", 1)[0] not in ups:
                    errors.append(f"{n['id']}.{f['name']}: from {ref} is not upstream")
    errors += [f"column {c} ({h}) has no nodes" for c, h in enumerate(data["heads"])
               if not any(n["col"] == c for n in data["nodes"])]
    return errors


def dedent(text: str) -> str:
    lines = text.split("\n")
    ind = min((len(l) - len(l.lstrip(" ")) for l in lines if l.strip()), default=0)
    return "\n".join(l[ind:] for l in lines)


def prepare(text: str) -> tuple[str, list[str]]:
    """Make a node's SQL a statement sqruff can parse; return it and the swapped-out placeholders."""
    holes: list[str] = []

    def hide(m: re.Match) -> str:  # python f-string {...} blocks are not SQL
        holes.append(re.sub(r"\s+", " ", m.group(0)))
        return f"zz_ph{len(holes) - 1}_"

    t = re.sub(r"\{[^{}]*\}", hide, dedent(text.replace("\t", "    "))).strip()
    t = re.sub(r"^(with\s+|,\s*)", "", t, flags=re.I).rstrip(", \n")
    # `name (` with no AS, also after a leading comma
    t = re.sub(r"(?m)^(\s*,?\s*)(?!AS\b)(\w+)\s*\((?=\s*\n\s*SELECT\b)", r"\1\2 AS (", t)
    if not re.match(r"(?i)select\b", t):
        t = "WITH " + t
        if t.rstrip().endswith(")"):
            t += "\nSELECT 1"
    return t + "\n", holes


def finish(out: str, holes: list[str]) -> str:
    out = out.strip()
    out = re.sub(r"\n?SELECT 1$", "", out).rstrip()
    out = re.sub(r"^WITH\s+", "", out)
    for i in reversed(range(len(holes))):
        out = out.replace(f"zz_ph{i}_", holes[i])
    return space(out)


def space(sql: str) -> str:
    out: list[str] = []
    for line in sql.split("\n"):
        prev = out[-1] if out else None
        if prev and prev.strip() and not prev.rstrip().endswith("(") and (CLAUSE.match(line) or SET_OP.match(prev)):
            out.append("")
        if prev is not None and not prev.strip() and not line.strip():
            continue  # no double blank lines
        out.append(line)
    sql = "\n".join(out)
    sql = re.sub(r"(?m)^\),\n(?=\w+ AS \()", "),\n\n", sql)
    return re.sub(r"(?m)^\)\n(?=SELECT\b)", ")\n\n", sql)


def tokens(sql: str) -> list[str]:
    return [t.lower() for t in re.findall(r"[A-Za-z_]\w*|\d+|'[^']*'", sql)]


def sqruff_bin() -> str:
    found = shutil.which("sqruff") or str(Path(sys.executable).parent / "sqruff")
    if not Path(found).exists():
        sys.exit("sqruff not found: run this script with `uv run`, which installs it")
    return found


def format_all(texts: dict[str, str], dialect: str) -> dict[str, str]:
    """Format every node in one sqruff run; keep a node's original text if sqruff changed its words."""
    prepared = {i: prepare(t) for i, t in texts.items()}
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / ".sqruff").write_text(SQRUFF_CONFIG.format(dialect=dialect))
        names = {i: f"n{k}.sql" for k, i in enumerate(prepared)}
        for i, (t, _) in prepared.items():
            (d / names[i]).write_text(t)
        subprocess.run([sqruff_bin(), "fix", "."], cwd=d, capture_output=True, text=True)
        result = {}
        for i, (t, holes) in prepared.items():
            out = (d / names[i]).read_text()
            if tokens(out) != tokens(t):
                print(f"WARN {i}: sqruff changed the SQL text, kept it unformatted", file=sys.stderr)
                out = t
            result[i] = finish(out, holes)
    return result


def assemble(index: Path) -> str:
    """Inline the template's stylesheets, scripts and fonts, so the page is one self-contained file."""
    root = index.parent

    def read(rel: str, closer: str) -> str:
        text = (root / rel).read_text()
        if closer in text.lower():
            sys.exit(f"{rel} contains {closer}, which would end its inline block early")
        return text

    def font(m: re.Match) -> str:
        data = base64.b64encode((root / m.group(2)).read_bytes()).decode()
        return f"url(data:font/woff2;base64,{data})"

    def style(m: re.Match) -> str:
        css = re.sub(r"""url\((["']?)([^)"']+\.woff2)\1\)""", font, read(m.group(1), "</style"))
        return f"<style>\n{css}</style>"

    page = index.read_text()
    page = re.sub(r'<link rel="stylesheet" href="([^"]+)">', style, page)
    return re.sub(r'<script src="([^"]+)"></script>', lambda m: f"<script>\n{read(m.group(1), '</script')}</script>", page)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("erd", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--sql", type=Path, help="source SQL file that node line ranges point into")
    ap.add_argument("--template", type=Path, default=ROOT / "assets" / "template" / "index.html")
    args = ap.parse_args()

    data = json.loads(args.erd.read_text())
    errors = validate(data)
    if errors:
        sys.exit("ERD JSON errors:\n  " + "\n  ".join(errors))

    ranged = {n["id"]: n["lines"] for n in data["nodes"] if n.get("lines")}
    texts = {n["id"]: n["sql"] for n in data["nodes"] if n.get("sql") and not n.get("lines")}
    if ranged:
        if not args.sql:
            sys.exit("nodes give line ranges: pass --sql QUERY.sql")
        lines = args.sql.read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n")
        for i, (a, b) in ranged.items():
            if b > len(lines):
                sys.exit(f"{i}: lines {a}-{b} run past the end of {args.sql} ({len(lines)} lines)")
            texts[i] = "\n".join(lines[a - 1:b])
    formatted = format_all(texts, data.get("dialect", "ansi"))
    for n in data["nodes"]:
        n.pop("lines", None)
        if n["id"] in formatted:
            n["sql"] = formatted[n["id"]]
    data.pop("$schema", None)

    page = assemble(args.template)
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("<", "\\u003c")  # no </script> inside
    page, n = SLOT.subn(lambda m: m.group(1) + blob + m.group(3), page, count=1)
    if n != 1:
        sys.exit(f"no erd-data slot in {args.template}")
    args.out.write_text(page)
    print(f"wrote {args.out}: {len(data['nodes'])} nodes, {len(data['relations'])} relations")


if __name__ == "__main__":
    main()
