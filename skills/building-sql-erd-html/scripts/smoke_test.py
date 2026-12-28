#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.66.1"]
# ///
"""Open a built ERD page in headless Chromium and check that it works.

usage: uv run scripts/smoke_test.py PAGE.html [--shot SHOT.png]

Checks script errors, box layout (no overlaps), collapse and expand, search, SQL links, SQL modes,
line numbers and the sidebar and wrap toggles, then saves a screenshot to look at.
Exits 1 on any error; a WARN line is worth a look but does not fail the run.
First run on a machine: uv run --with playwright==1.66.1 playwright install chromium
Where that browser cannot run (NixOS), a Chromium or Chrome on PATH is used instead, or the one in $ERD_BROWSER.
"""
import os
import sys

if os.environ.pop("PYTHONPATH", None) is not None:  # a foreign PYTHONPATH (devbox, nix) shadows uv's packages
    os.execv(sys.executable, [sys.executable, *sys.argv])

import argparse
import shutil
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

CHECKS = """() => {
  const out = [], err = [];
  const els = Object.entries(boxes);  // the page's id -> box map
  const shown = () => els.map(e => e[1]).filter(b => b.style.display !== 'none').length;
  out.push(`boxes ${els.length} of ${E.length} nodes, shown ${shown()}`);
  if (els.length !== E.length || shown() !== E.length) err.push('not every node is shown');
  // boxes must not overlap
  const rects = els.map(([id, b]) => [id, b.getBoundingClientRect()]);
  const overlaps = [];
  rects.forEach(([a, r], i) => rects.slice(i + 1).forEach(([b, s]) => {
    if (r.left < s.right && s.left < r.right && r.top < s.bottom && s.top < r.bottom) overlaps.push(`${a}/${b}`);
  }));
  out.push(overlaps.length ? `ERROR overlapping boxes: ${overlaps.length}` : 'no overlapping boxes');
  if (overlaps.length) err.push('overlap');
  const tgs = document.querySelectorAll('.tg');
  if (tgs.length) {
    const tg = [...tgs].at(-1);  // the output's toggle hides the most
    tg.click(); const hid = shown(); tg.click();
    out.push(`collapse last toggle: shown ${hid}, expanded again: ${shown()}`);
    if (hid >= E.length || shown() !== E.length) err.push('collapse/expand');
  }
  // search the first CTE's title: dropdown opens, Enter pins it
  const q = document.getElementById('q'), first = E.find(e => e[1] !== 'src')[3];
  q.focus(); q.value = first; q.dispatchEvent(new Event('input'));
  q.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
  const items = document.querySelectorAll('#qlist .qi').length;
  out.push(`search "${first}": ${items} item(s), pinned ${selected}`);
  if (!items || !selected) err.push('search');
  q.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  // every relation's source should be a link in its consumer's SQL
  const missing = R.filter(([a, b]) => SQL[b]).filter(([a, b]) => {
    showSql(b); return !document.querySelector(`#dsql .ref[data-id="${a}"]`); }).map(([a, b]) => `${a} in ${b}`);
  out.push(missing.length ? `WARN source links missing (CROSS APPLY, comma joins or names the page cannot map): ${missing.join(', ')}` : 'every relation source is a link in the SQL');
  for (const m of ['direct', 'chain', 'node']) document.querySelector(`.seg button[data-m="${m}"]`).click();
  const badLines = Object.keys(SQL).filter(id => { showSql(id); const raw = dsql.dataset.raw;
    return dsql.querySelectorAll('.ln').length !== raw.split('\\n').length || dsql.textContent !== raw.replace(/\\n/g, ''); });
  out.push(badLines.length ? `ERROR line numbers wrong in: ${badLines.join(', ')}` : 'line numbers match the SQL');
  if (badLines.length) err.push('line numbers');
  const main = document.getElementById('main'), side0 = main.classList.contains('side-open');
  document.getElementById('sidetg').click(); const side1 = main.classList.contains('side-open'); document.getElementById('sidetg').click();
  out.push(`sidebar: ${side0 ? 'open' : 'collapsed'} at load, ${side1 && !main.classList.contains('side-open') ? 'toggles' : 'BROKEN'}`);
  if (side0 || !side1) err.push('sidebar');
  const wb = document.getElementById('dwrap'), dr = document.getElementById('drawer');
  const wrap0 = dr.classList.contains('wrap'); wb.click(); const wrap1 = dr.classList.contains('wrap'); wb.click();
  out.push(`soft wrap: ${wrap0 ? 'on' : 'off'} at load, ${wrap1 !== wrap0 && dr.classList.contains('wrap') === wrap0 ? 'toggles' : 'BROKEN'}`);
  if (wrap1 === wrap0) err.push('wrap');
  return { out, err };
}"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("page", type=Path)
    ap.add_argument("--shot", type=Path, help="screenshot path (default: PAGE with .png)")
    args = ap.parse_args()
    shot = args.shot or args.page.with_suffix(".png")

    errors: list[str] = []
    with sync_playwright() as p:
        system = os.environ.get("ERD_BROWSER") or next(
            filter(None, map(shutil.which, ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable"])), None)
        try:
            browser = p.chromium.launch(executable_path=system) if os.environ.get("ERD_BROWSER") else p.chromium.launch()
        except Error as e:
            if not system:
                sys.exit(f"{e.message.splitlines()[0]}\nrun once: uv run --with playwright==1.66.1 playwright install chromium,"
                         " or put a Chromium on PATH")
            browser = p.chromium.launch(executable_path=system)
        page = browser.new_page(viewport={"width": 1600, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.goto(args.page.resolve().as_uri())
        page.wait_for_timeout(300)
        result = page.evaluate(CHECKS)
        # reload for a clean screenshot: first node pinned so its SQL shows
        page.reload()
        page.wait_for_timeout(300)
        page.evaluate("() => { const id = E.find(e => e[1] !== 'src')[0]; boxes[id].click(); }")
        page.wait_for_timeout(300)
        page.screenshot(path=str(shot))
        browser.close()

    print("\n".join(result["out"]))
    print(f"screenshot: {shot}")
    errors += result["err"]
    print(f"ERRORS: {' | '.join(errors)}" if errors else "no script errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
