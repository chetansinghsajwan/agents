// SQL window: syntax highlighting, links to source nodes, line numbers and the three SQL modes.

// scroll the SQL preview to the first search match
// a node's own inner CTEs are not links
function unlinkSelf(id) {
    dsql.querySelectorAll(`.ref[data-id="${id}"]`).forEach((a) => a.replaceWith(...a.childNodes));
}
function revealMark() {
    const m = dsql.querySelector('mark');
    if (m)
        dsql.scrollTop +=
            m.getBoundingClientRect().top -
            dsql.getBoundingClientRect().top -
            dsql.clientHeight / 3;
}
const KW =
    'SELECT FROM WHERE GROUP BY ORDER HAVING PARTITION OVER AS WITH DECLARE SET VALUES APPLY TOP ASC DESC INTO LIMIT LEFT RIGHT FULL INNER OUTER CROSS JOIN ON AND OR NOT IN IS NULL EXISTS CASE WHEN THEN ELSE END UNION ALL CREATE REPLACE TABLE DISTINCT'.split(
        ' ',
    );
const TOK = /(--[^\n]*)|(\{[^}]*\})|('(?:[^']|'')*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)(\s*\()?/g;
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const mk = (w) => (marks.has(w.toLowerCase()) ? `<mark>${w}</mark>` : w);
// node id by lower-case name: its id, or any CTE its SQL defines (a node can bundle several);
// a source table is written as {catalog}.prep.{src}_<id>, so a leading _ is dropped
const REFID = Object.fromEntries([
    ...E.flatMap(([id]) =>
        [...(SQL[id] ?? '').matchAll(/^\s*(\w+)\s+AS\s*\(/gim)].map((m) => [
            m[1].toLowerCase(),
            id,
        ]),
    ),
    ...E.map((e) => [e[0].toLowerCase(), e[0]]),
]);
const refId = (w) => {
    const l = w.toLowerCase();
    return REFID[l] ?? (l[0] === '_' ? REFID[l.slice(1)] : undefined);
};
function highlight(src) {
    let out = '',
        last = 0,
        m;
    // after FROM or JOIN, follow the (maybe qualified) table name; its last part becomes a link when it names a node
    let inRef = false,
        refStart = null;
    TOK.lastIndex = 0;
    while ((m = TOK.exec(src))) {
        const gap = src.slice(last, m.index);
        if (inRef && !(refStart === null ? /^\s*$/ : /^[\s.[\]"`]*$/).test(gap)) inRef = false;
        out += esc(gap);
        const [all, cm, ph, st, nm, word, paren] = m;
        const end = m.index + all.length;
        if (inRef && refStart === null) refStart = out.length;
        if (cm) {
            out += `<span class="cm">${esc(cm)}</span>`;
            inRef = false;
        } else if (ph) out += `<span class="ph">${esc(ph)}</span>`;
        else if (st) {
            out += `<span class="st">${esc(st)}</span>`;
            inRef = false;
        } else if (nm) {
            out += `<span class="nm">${nm}</span>`;
            inRef = false;
        } else if (KW.includes(word.toUpperCase())) {
            out += `<span class="k">${word}</span>${esc(paren ?? '')}`;
            inRef = !paren && /^(FROM|JOIN)$/i.test(word);
            refStart = null;
        } else if (paren) {
            out += `<span class="fn">${mk(word)}</span>${esc(paren)}`;
            inRef = false;
        } else if (inRef && !/^[\]"`]?\./.test(src.slice(end))) {
            // last part of the name
            const id = refId(word);
            if (id)
                out =
                    out.slice(0, refStart) +
                    `<a class="ref" href="#" data-id="${id}" style="--kc:var(--c-${KIND[id]})" title="Jump to ${TITLE[id]} (${KT[KIND[id]][1]})">` +
                    out.slice(refStart) +
                    mk(word) +
                    '</a>';
            else out += mk(word);
            inRef = false;
        } else out += mk(word);
        last = end;
    }
    return numberLines(out + esc(src.slice(last)));
}
// one block per line, for the line-number gutter; tags open across a line break are closed and reopened
function numberLines(h) {
    const open = [];
    return h
        .split('\n')
        .map((line) => {
            const head = open.join('');
            for (const [t] of line.matchAll(/<\/?[a-z][^>]*>/g))
                t[1] === '/' ? open.pop() : open.push(t);
            const tail = open
                .map((t) => `</${t.match(/^<(\w+)/)[1]}>`)
                .reverse()
                .join('');
            return `<span class="ln">${head}${line}${tail}</span>`;
        })
        .join('');
}
const dsql = document.getElementById('dsql');
function clearSql() {
    shownId = null;
    document.getElementById('dtitle').textContent = 'SQL';
    document.getElementById('dsum').textContent =
        'Hover a node to preview its SQL, or click it to keep the preview.';
    dsql.dataset.raw = '';
    dsql.innerHTML = '';
}
let sqlMode = 'node',
    shownId = null;
// own SQL plus every upstream CTE (or only the direct parents), in column order (columns follow dependency depth);
// with every parent it is one runnable query
function chainSql(id, direct = false) {
    const ups = new Set(direct ? (fedBy[id] ?? []) : upstream(id));
    const own = SQL[id];
    const ctes = E.map((e) => e[0])
        .filter((u) => ups.has(u) && SQL[u])
        .map((u) => SQL[u]);
    const isCte = /^\w+ AS \(/.test(own);
    let q;
    if (isCte) {
        const tail = /\)\s*$/.test(own)
            ? `\nSELECT * FROM ${[...own.matchAll(/^(\w+) AS \(/gm)].at(-1)[1]}`
            : '';
        q = 'WITH ' + [...ctes, own].join(',\n\n') + (tail && '\n' + tail);
    } else {
        q = ctes.length ? 'WITH ' + ctes.join(',\n\n') + '\n\n' + own : own;
    }
    return PRELUDE ? PRELUDE + '\n\n' + q : q;
}
function showSql(id) {
    shownId = id;
    const own = SQL[id];
    if (own && sqlMode !== 'node') {
        document.getElementById('dtitle').textContent =
            `${TITLE[id]} with ${sqlMode === 'direct' ? 'direct' : 'all'} parents`;
        document.getElementById('dsum').textContent = DESC[id] ?? '';
        dsql.dataset.raw = chainSql(id, sqlMode === 'direct');
        dsql.innerHTML = highlight(dsql.dataset.raw);
        unlinkSelf(id);
        revealMark();
        return;
    }
    const text =
        own ??
        R.filter((r) => r[0] === id && SQL[r[1]])
            .map((r) => `-- used in ${r[1]}\n${SQL[r[1]]}`)
            .join('\n\n');
    document.getElementById('dtitle').textContent = own
        ? TITLE[id]
        : `${TITLE[id]}: source table, SQL of the CTEs that read it`;
    document.getElementById('dsum').textContent = DESC[id] ?? '';
    dsql.dataset.raw = text || '-- no SQL';
    dsql.innerHTML = highlight(dsql.dataset.raw);
    unlinkSelf(id);
    revealMark();
}
dsql.addEventListener('click', (e) => {
    const a = e.target.closest('.ref');
    if (a) {
        e.preventDefault();
        jumpTo(a.dataset.id);
    }
});
document.querySelectorAll('.seg button').forEach((b) =>
    b.addEventListener('click', () => {
        sqlMode = b.dataset.m;
        document.querySelectorAll('.seg button').forEach((x) => x.classList.toggle('on', x === b));
        if (shownId) showSql(shownId);
    }),
);
document.querySelector('.seg button[data-m="node"]').classList.add('on');
