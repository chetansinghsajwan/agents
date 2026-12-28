// Search: fuzzy matching over names, columns and SQL words, the results dropdown, keyboard steps.

// search: matches node names, subtitles and column names; non-matches dim, Enter steps through hits
const q = document.getElementById('q'),
    qn = document.getElementById('qn');
let hits = [],
    hitAt = -1;
// fuzzy match: query letters in order; runs and word starts (incl. camelCase) score higher,
// a match spread over more than 3x the query length is rejected; a plain substring always wins
function fuzzy(t, raw) {
    const s = raw.toLowerCase(),
        at = s.indexOf(t);
    if (at >= 0) return 100 + t.length * 3 - Math.min(at, 5);
    if (t.length < 3) return 0; // one or two letters fuzzy-match nearly anything
    let best = 0;
    for (let k = s.indexOf(t[0]); k >= 0; k = s.indexOf(t[0], k + 1)) {
        let score = 0,
            j = 0,
            prev = k - 2,
            i = k;
        for (; i < s.length && j < t.length; i++) {
            if (s[i] !== t[j]) continue;
            const start =
                i === 0 ||
                /[^a-z0-9]/i.test(raw[i - 1]) ||
                (/[A-Z]/.test(raw[i]) && /[a-z]/.test(raw[i - 1]));
            score += i === prev + 1 ? 3 : start ? 2 : 0;
            prev = i;
            j++;
        }
        if (j === t.length && prev - k < t.length * 3) best = Math.max(best, score);
    }
    return best;
}
let codeWords = null,
    marks = new Set(),
    why = {};
function applySearch() {
    const terms = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),
        t = terms.length > 0;
    // identifiers in each node's own SQL, keywords left out
    codeWords ??= Object.fromEntries(
        E.map(([id]) => [
            id,
            [...new Set((SQL[id] ?? '').match(/[A-Za-z_]\w*/g) ?? [])].filter(
                (w) => !KW.includes(w.toUpperCase()),
            ),
        ]),
    );
    const scored = [];
    marks = new Set();
    why = {};
    for (const [id, , , title, sub, fields] of E) {
        const d = boxes[id],
            rows = d.querySelectorAll('.f'),
            rowHit = fields.map(() => false),
            codeHit = new Set();
        let total = 0,
            named = false,
            nameHit = false;
        // every term must match somewhere in the node; its best place counts
        const ok =
            t &&
            terms.every((term) => {
                const name = Math.max(
                    fuzzy(term, id),
                    fuzzy(term, title),
                    sub ? fuzzy(term, sub) : 0,
                );
                if (name) nameHit = true;
                let col = 0;
                fields.forEach(([n], i) => {
                    const sc = fuzzy(term, n);
                    if (sc) rowHit[i] = true;
                    col = Math.max(col, sc);
                });
                let code = 0;
                for (const w of codeWords[id]) {
                    const sc = fuzzy(term, w);
                    if (sc) {
                        marks.add(w.toLowerCase());
                        codeHit.add(w);
                        code = Math.max(code, sc);
                    }
                }
                if (name || col) named = true;
                const best = Math.max(name * 1.2, col, code * 0.8);
                total += best;
                return best > 0;
            });
        rows.forEach((r, i) => r.classList.toggle('hit', !!ok && rowHit[i]));
        d.classList.toggle('hit', !!ok);
        d.classList.toggle('code', !!ok && !named);
        if (t && !selected) d.classList.toggle('dim', !ok);
        if (ok && d.style.display !== 'none') scored.push([total, id]);
        if (ok)
            why[id] = {
                name: nameHit,
                cols: fields.filter((f, i) => rowHit[i]).map((f) => f[0]),
                code: [...codeHit],
            };
    }
    hits = scored.sort((a, b) => b[0] - a[0]).map((x) => x[1]); // best match first, for Enter
    if (!t) marks.clear();
    if (t && !selected)
        paths.forEach((r) =>
            r.p.classList.toggle('dim', !(hits.includes(r.a) && hits.includes(r.b))),
        );
    qn.textContent = !t
        ? ''
        : hits.length
          ? `${hitAt >= 0 ? hitAt + 1 + '/' : ''}${hits.length}`
          : 'none';
    renderList();
}
// dropdown of ranked hits under the search box, open while it has focus and text
const qlist = document.getElementById('qlist');
function renderList() {
    qlist.hidden = !(document.activeElement === q && q.value.trim());
    if (qlist.hidden) return;
    if (!hits.length) {
        qlist.innerHTML = '<div class="qe">No matches</div>';
        return;
    }
    const few = (xs, n = 3) =>
        xs.slice(0, n).join(', ') + (xs.length > n ? ` +${xs.length - n}` : '');
    qlist.innerHTML = hits
        .map((id, i) => {
            const w = why[id],
                k = KIND[id];
            const where = [
                w.name && 'name',
                w.cols.length && 'columns: ' + few(w.cols),
                w.code.length && 'SQL: ' + few(w.code),
            ]
                .filter(Boolean)
                .join(' \u00b7 ');
            return `<div class="qi${i === hitAt ? ' on' : ''}" data-i="${i}" title="${KT[k][1]}"><span class="kt" style="--kc:var(--c-${k})">${KT[k][0]}</span><div><b>${esc(TITLE[id])}</b><small>${esc(where)}</small></div></div>`;
        })
        .join('');
    const on = qlist.querySelector('.on'); // keep the active item in view
    if (
        on &&
        (on.offsetTop < qlist.scrollTop ||
            on.offsetTop + on.offsetHeight > qlist.scrollTop + qlist.clientHeight)
    )
        qlist.scrollTop = on.offsetTop - qlist.clientHeight / 2;
}
qlist.addEventListener('mousedown', (e) => {
    e.preventDefault(); // keep focus in the search box
    const it = e.target.closest('.qi');
    if (it) {
        hitAt = +it.dataset.i;
        jumpTo(hits[hitAt]);
    }
});
q.addEventListener('focus', renderList);
q.addEventListener('blur', () => {
    qlist.hidden = true;
});
function goHit(step) {
    if (!hits.length) return;
    hitAt = (hitAt + step + hits.length) % hits.length;
    jumpTo(hits[hitAt]);
}
q.addEventListener('input', () => {
    hitAt = -1;
    if (selected) {
        selected = null;
        reset();
    } else applySearch();
});
q.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        goHit(e.shiftKey ? -1 : 1);
    }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        goHit(e.key === 'ArrowDown' ? 1 : -1);
    }
    if (e.key === 'Escape') {
        q.value = '';
        hitAt = -1;
        q.blur();
    }
});
addEventListener('keydown', (e) => {
    if (e.key === '/' && document.activeElement !== q) {
        e.preventDefault();
        q.focus();
        q.select();
    }
});
