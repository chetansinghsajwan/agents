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
// table aliases: each FROM/JOIN source gets a colour slot within its top-level statement
// (a CTE or the final SELECT); its alias, or its name when it has none, marks it through the SQL
const NOT_ALIAS = new Set([
    ...KW,
    ...'USING NATURAL SEMI ANTI LATERAL PIVOT UNPIVOT QUALIFY WINDOW TABLESAMPLE'.split(' '),
]);
const FROM_REF = /\b(?:FROM|JOIN)\s+([\w.`"[\]{}$]+)(?:\s+(?:AS\s+)?([A-Za-z_]\w*))?/gi;
const ALIAS_SLOTS = 6;
function aliasScopes(src) {
    const scopes = [],
        at = {};
    let pos = 0;
    for (const line of src.split('\n')) {
        const head = line.match(/^(?:WITH\s+)?(\w+) AS \(|^SELECT\b/i);
        // own: the node a statement belongs to; the final SELECT has none and belongs to the node shown
        if (!scopes.length || head)
            scopes.push({ start: pos, names: {}, own: head?.[1] ? refId(head[1]) : null });
        pos += line.length + 1;
    }
    scopes.forEach((sc, si) => {
        const text = src.slice(sc.start, scopes[si + 1]?.start ?? src.length);
        let n = 0;
        for (const r of text.matchAll(FROM_REF)) {
            const [all, name] = r;
            const last = name
                .replace(/\{[^}]*\}/g, '')
                .split('.')
                .pop()
                .replace(/[`"[\]]/g, '');
            if (!/^\w+$/.test(last)) continue;
            const alias = r[2] && !NOT_ALIAS.has(r[2].toUpperCase()) ? r[2] : null;
            const info = {
                key: `${si}:${(alias ?? last).toLowerCase()}`,
                slot: n++ % ALIAS_SLOTS,
                id: refId(last),
            };
            const nameAt = sc.start + r.index + all.indexOf(name);
            at[nameAt + name.lastIndexOf(last)] = info;
            if (alias) at[sc.start + r.index + all.length - alias.length] = info;
            sc.names[(alias ?? last).toLowerCase()] = info;
        }
    });
    return { scopes, at };
}
const CTE_HEAD = /\s+AS\s*\(/y;
let sqlScopes = []; // statements of the SQL on show, for tracing its columns
function highlight(src) {
    let out = '',
        last = 0,
        m;
    const { scopes, at } = aliasScopes(src);
    sqlScopes = scopes;
    let si = 0;
    // a word that names an alias in this statement, not a column after a dot and not a CTE header
    const al = (word, i) => {
        while (scopes[si + 1] && i >= scopes[si + 1].start) si++;
        CTE_HEAD.lastIndex = i + word.length;
        const info =
            at[i] ??
            (src[i - 1] !== '.' && !CTE_HEAD.test(src)
                ? scopes[si]?.names[word.toLowerCase()]
                : null);
        if (info)
            return `<span class="al" data-al="${info.key}" style="--ac:var(--a${info.slot})">${mk(word)}</span>`;
        // any other word may be a column: after alias. it names that node's column, else a column of its statement
        const q = src[i - 1] === '.' && src.slice(Math.max(0, i - 80), i - 1).match(/(\w+)\W?$/);
        const qi = q && scopes[si]?.names[q[1].toLowerCase()];
        return qi?.id
            ? `<span class="w" data-k="${qi.id.toLowerCase()}.${word.toLowerCase()}">${mk(word)}</span>`
            : `<span class="w" data-s="${si}">${mk(word)}</span>`;
    };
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
                    al(word, m.index) +
                    '</a>';
            else out += al(word, m.index);
            inRef = false;
        } else out += al(word, m.index);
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
    relight();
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
        relight();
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
    relight();
}
dsql.addEventListener('click', (e) => {
    const a = e.target.closest('.ref');
    if (a) {
        e.preventDefault();
        jumpTo(a.dataset.id);
        return;
    }
    // clicking an alias pins its uses until it is clicked again or Esc
    const al = e.target.closest('.al');
    if (al) {
        aliasPin = aliasPin === al.dataset.al ? null : al.dataset.al;
        lightAlias(aliasPin);
    }
});
// hovering an alias or table name lights up every use of it and the lines they sit on
let aliasPin = null;
function lightAlias(key) {
    dsql.querySelectorAll('.hot').forEach((x) => x.classList.remove('hot', 'pin'));
    if (!key) return;
    dsql.querySelectorAll(`.al[data-al="${CSS.escape(key)}"]`).forEach((x) => {
        x.classList.add('hot');
        x.classList.toggle('pin', key === aliasPin);
        x.closest('.ln')?.classList.add('hot');
    });
}
dsql.addEventListener('mouseover', (e) => {
    if (!aliasPin) lightAlias(e.target.closest('.al')?.dataset.al ?? null);
});
dsql.addEventListener('mouseleave', () => {
    if (!aliasPin) lightAlias(null);
});
// a new render drops an alias pin (keys are per statement) and puts back the field trace
let litRaw = null;
function relight() {
    if (dsql.dataset.raw !== litRaw) aliasPin = null;
    litRaw = dsql.dataset.raw;
    lightAlias(aliasPin);
    if (typeof lightField === 'function') lightField(fieldPin ?? fieldHover);
}
document.querySelectorAll('.seg button').forEach((b) =>
    b.addEventListener('click', () => {
        sqlMode = b.dataset.m;
        document.querySelectorAll('.seg button').forEach((x) => x.classList.toggle('on', x === b));
        if (shownId) showSql(shownId);
    }),
);
document.querySelector('.seg button[data-m="node"]').classList.add('on');
