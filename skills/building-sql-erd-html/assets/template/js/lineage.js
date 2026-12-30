// Lineage: hovering a column traces where it comes from and where it goes, on the chart and in the SQL.

// each field's `from` lists the parent fields it is made from, as node.field; keys are lower-case
const UP = {},
    DOWN = {},
    ROW = {};
for (const [id, , , , , fields] of E)
    for (const [n, , , from] of fields) {
        const k = `${id}.${n}`.toLowerCase();
        UP[k] = from.map((p) => p.toLowerCase());
        UP[k].forEach((p) => (DOWN[p] ??= []).push(k));
    }
document.querySelectorAll('.f[data-k]').forEach((r) => (ROW[r.dataset.k.toLowerCase()] = r));
const walk = (k, g, seen) => {
    for (const x of g[k] ?? [])
        if (!seen.has(x)) {
            seen.add(x);
            walk(x, g, seen);
        }
    return seen;
};
const lineage = (k) => new Set([k, ...walk(k, UP, new Set()), ...walk(k, DOWN, new Set())]);
const nodeOf = (k) => k.slice(0, k.indexOf('.'));
// a spec name such as email_flag_1..8 stands for email_flag_1 to email_flag_8
function names(field) {
    const m = field.match(/^(.*?)(\d+)\.\.(\d+)$/);
    if (!m) return [field];
    const out = [];
    for (let i = +m[2]; i <= +m[3]; i++) out.push(m[1] + i);
    return out;
}

let fieldHover = null,
    fieldPin = null;
function lightField(k) {
    stage.classList.toggle('flin', !!k);
    document
        .querySelectorAll('.f.lin, .box.flin')
        .forEach((x) => x.classList.remove('lin', 'me', 'pin', 'flin'));
    dsql.querySelectorAll('.fw, .fwl').forEach((x) => x.classList.remove('fw', 'fwl'));
    if (!k) return;
    const keys = lineage(k);
    for (const x of keys) {
        const r = ROW[x];
        if (!r) continue;
        r.classList.add('lin');
        r.classList.toggle('me', x === k);
        r.classList.toggle('pin', x === k && k === fieldPin);
        r.closest('.box').classList.add('flin');
    }
    // in the SQL: alias.column matches exactly; a bare column matches by name in a statement
    // of its own node or of a node that statement reads
    const exact = new Set(),
        byNode = {};
    for (const x of keys)
        for (const n of names(x.slice(x.indexOf('.') + 1))) {
            exact.add(`${nodeOf(x)}.${n}`);
            (byNode[nodeOf(x)] ??= new Set()).add(n);
        }
    const own = (sc) => (sc.own ?? shownId ?? '').toLowerCase();
    dsql.querySelectorAll('.w').forEach((w) => {
        let hit;
        if (w.dataset.k) hit = exact.has(w.dataset.k);
        else {
            const sc = sqlScopes[+w.dataset.s];
            const n = w.textContent.toLowerCase();
            hit =
                !!sc &&
                [own(sc), ...Object.values(sc.names).map((i) => i.id?.toLowerCase())].some((id) =>
                    byNode[id]?.has(n),
                );
        }
        if (!hit) return;
        w.classList.add('fw');
        w.closest('.ln')?.classList.add('fwl');
    });
}
// the field a word of the SQL names, when it is a column on the chart
function wordField(w) {
    if (w.dataset.k) return ROW[w.dataset.k] ? w.dataset.k : null;
    const sc = sqlScopes[+w.dataset.s];
    const k = sc && `${(sc.own ?? shownId ?? '').toLowerCase()}.${w.textContent.toLowerCase()}`;
    return k && ROW[k] ? k : null;
}
const traceText = (k) =>
    `${k}: ${lineage(k).size - 1} linked column(s)${k === fieldPin ? ', pinned: click it again or press Esc to release' : ''}`;
function setField(k) {
    fieldHover = k;
    if (fieldPin) return;
    lightField(k);
    if (k) info.textContent = traceText(k);
}
function pinField(k) {
    fieldPin = fieldPin === k ? null : k;
    lightField(fieldPin ?? fieldHover);
    if (fieldPin) info.textContent = traceText(fieldPin);
}
Object.values(ROW).forEach((r) => {
    const k = r.dataset.k.toLowerCase();
    r.addEventListener('mouseenter', () => setField(k));
    r.addEventListener('mouseleave', () => setField(null));
    // clicking a column pins its trace and its node, so the SQL stays on show
    r.addEventListener('click', (e) => {
        e.stopPropagation();
        const id = r.closest('.box') === boxes[selected] ? selected : null;
        if (!id) {
            selected = Object.keys(boxes).find((b) => boxes[b] === r.closest('.box'));
            reset();
        }
        pinField(k);
    });
});
dsql.addEventListener('mouseover', (e) => {
    const w = e.target.closest('.w');
    setField(w ? wordField(w) : null);
});
dsql.addEventListener('mouseleave', () => setField(null));
dsql.addEventListener('click', (e) => {
    const w = e.target.closest('.w');
    const k = w && wordField(w);
    if (k) pinField(k);
});
// Esc, a click on empty chart or a click on a box releases a pinned column
const unpinField = () => {
    fieldPin = null;
    lightField(fieldHover);
};
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        aliasPin = null;
        lightAlias(null);
        unpinField();
    }
});
document.getElementById('wrap').addEventListener('click', unpinField);
Object.values(boxes).forEach((d) => d.addEventListener('click', unpinField));
