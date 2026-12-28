// Chart: node boxes, column headings, link paths, layout, collapsing branches, hover and pin focus.

const W = 260,
    GAP = 150,
    VGAP = 34,
    TOP = 28;
const stage = document.getElementById('stage');
const pos = {},
    boxes = {};
const NS = 'http://www.w3.org/2000/svg';
const feeds = {}; // id -> ids it feeds (downstream)
const fedBy = {}; // id -> ids feeding it (upstream)
R.forEach(([a, b]) => {
    (feeds[a] ??= []).push(b);
    (fedBy[b] ??= []).push(a);
});
const collapsed = new Set(); // all branches start expanded

for (const [id, kind, col, title, sub, fields] of E) {
    const d = document.createElement('div');
    d.className = 'box ' + kind;
    const tg = fedBy[id]
        ? '<button class="tg" title="Collapse or expand the branch that feeds this node"></button>'
        : '';
    d.innerHTML =
        `<h2>${tg}${title}${sub ? `<small>${sub}</small>` : ''}</h2>` +
        fields
            .map(
                ([n, f, t]) =>
                    `<div class="f"><span>${n}</span>${t ? `<i>${t}</i>` : ''}${f ? `<b>${f}</b>` : ''}</div>`,
            )
            .join('');
    stage.appendChild(d);
    pos[id] = { col, x: col * (W + GAP), y: 0 };
    boxes[id] = d;
}

const heads = DATA.heads;
heads.forEach((t, i) => {
    const d = document.createElement('div');
    d.className = 'colhead';
    d.style.left = i * (W + GAP) + 'px';
    d.textContent = t;
    stage.appendChild(d);
});

const width = heads.length * (W + GAP) - GAP;
let height = 0;
// scroll room so the floating SQL window never covers the last column
const fitStage = () => {
    stage.style.cssText = `width:${width + document.getElementById('drawer').offsetWidth + 48}px;height:${height}px`;
};
const svg = document.createElementNS(NS, 'svg');
stage.insertBefore(svg, stage.firstChild);

const paths = R.map(([a, b, kind, cond]) => {
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('class', kind);
    svg.appendChild(p);
    return { a, b, kind, cond, p };
});

// a node stays visible while it has no consumers, or at least one visible consumer that is not collapsed,
// so a table shared with an expanded branch never disappears
function visibleSet() {
    const memo = {};
    const vis = (id) =>
        (memo[id] ??= !feeds[id] || feeds[id].some((c) => vis(c) && !collapsed.has(c)));
    return new Set(E.map((e) => e[0]).filter(vis));
}

function layout() {
    const vis = visibleSet();
    const colY = {};
    for (const [id] of E) {
        const d = boxes[id],
            P = pos[id];
        d.style.display = vis.has(id) ? '' : 'none';
        if (!vis.has(id)) continue;
        P.y = colY[P.col] ?? TOP;
        d.style.left = P.x + 'px';
        d.style.top = P.y + 'px';
        colY[P.col] = P.y + d.offsetHeight + VGAP; // measured, so wrapped titles never overlap
        const tg = d.querySelector('.tg');
        if (tg) {
            const hidden = upstream(id).filter((u) => !vis.has(u)).length;
            tg.classList.toggle('closed', collapsed.has(id));
            tg.innerHTML =
                (collapsed.has(id) ? ICON.right : ICON.down) +
                (collapsed.has(id) && hidden ? `<span>+${hidden}</span>` : '');
        }
    }
    height = Math.max(...Object.values(colY));
    svg.setAttribute('width', width);
    svg.setAttribute('height', height);
    fitStage();
    for (const r of paths) {
        const show = vis.has(r.a) && vis.has(r.b) && !collapsed.has(r.b);
        r.p.style.display = show ? '' : 'none';
        if (!show) continue;
        const A = pos[r.a],
            B = pos[r.b];
        const x1 = A.x + W,
            y1 = A.y + 20,
            x2 = B.x,
            y2 = B.y + 20;
        const dx = Math.max(60, (x2 - x1) / 2);
        r.p.setAttribute('d', `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}`);
        r.g = [x1, y1, dx, x2, y2];
    }
}

function upstream(id, seen = new Set()) {
    for (const u of fedBy[id] ?? [])
        if (!seen.has(u)) {
            seen.add(u);
            upstream(u, seen);
        }
    return [...seen];
}

const info = document.getElementById('info');
const label = { join: 'JOIN', cross: 'CROSS JOIN', derive: 'FROM', union: 'UNION ALL' };
function focus(ids, edges, text) {
    Object.entries(boxes).forEach(([id, d]) => d.classList.toggle('dim', !ids.has(id)));
    paths.forEach((r) => {
        r.p.classList.toggle('hi', edges.has(r));
        r.p.classList.toggle('dim', !edges.has(r));
    });
    info.textContent = text;
}
let selected = null;
const HINT =
    'Hover to highlight, click a box to pin it, click again to unpin. The arrow on a box collapses the branch feeding it. Press / to search names, columns and SQL; Enter for the next match.';
function focusNode(id) {
    const es = new Set(paths.filter((r) => r.a === id || r.b === id));
    const ids = new Set([id]);
    es.forEach((r) => {
        ids.add(r.a);
        ids.add(r.b);
    });
    focus(ids, es, `${id}: ${es.size} relationship(s)`);
    showSql(id);
}
function reset() {
    Object.entries(boxes).forEach(([id, d]) => {
        d.classList.remove('dim');
        d.classList.toggle('sel', id === selected);
    });
    paths.forEach((r) => r.p.classList.remove('hi', 'dim'));
    info.textContent = HINT;
    if (selected) focusNode(selected);
    else clearSql();
    applySearch(); // only rings and the counter while a node is pinned
    updateChips();
}
// pin a node and scroll it into the part of the chart the SQL window leaves visible
function jumpTo(id) {
    if (boxes[id].style.display === 'none') {
        // open the collapsed branches hiding it
        for (const c of [...collapsed]) if (upstream(c).includes(id)) collapsed.delete(c);
        layout();
    }
    const P = pos[id],
        wrap = document.getElementById('wrap');
    selected = id;
    reset();
    const free = wrap.clientWidth - document.getElementById('drawer').offsetWidth - 32;
    wrap.scrollTo({
        left: 24 + P.x + W / 2 - free / 2,
        top: 64 + P.y - wrap.clientHeight / 3,
        behavior: 'smooth',
    });
}
// visible part of the stage, in stage coordinates (wrap padding 24/64, SQL window on the right)
function viewRect() {
    const wrap = document.getElementById('wrap');
    const l = wrap.scrollLeft - 24,
        t = wrap.scrollTop - 64;
    return {
        l,
        t,
        r: l + wrap.clientWidth - document.getElementById('drawer').offsetWidth - 32,
        b: t + wrap.clientHeight,
    };
}
paths.forEach((r) => {
    r.p.addEventListener(
        'mouseenter',
        () =>
            !selected &&
            focus(
                new Set([r.a, r.b]),
                new Set([r]),
                `${r.a} -> ${r.b} [${label[r.kind]}]: ${r.cond}`,
            ),
    );
    r.p.addEventListener('mouseleave', () => !selected && reset());
});
Object.entries(boxes).forEach(([id, d]) => {
    d.addEventListener('mouseenter', () => {
        hovered = id;
        if (!selected) {
            focusNode(id);
            updateChips();
        }
    });
    // moving onto one of the node's chips keeps the hover preview, so the chip can be clicked
    d.addEventListener('mouseleave', (e) => {
        if (e.relatedTarget?.closest?.('.chip')) return;
        hovered = null;
        if (!selected) reset();
    });
    d.addEventListener('click', (e) => {
        e.stopPropagation();
        selected = selected === id ? null : id;
        reset();
    });
    d.querySelector('.tg')?.addEventListener('click', (e) => {
        e.stopPropagation(); // toggling a branch must not pin or unpin
        collapsed.has(id) ? collapsed.delete(id) : collapsed.add(id);
        layout();
        if (selected && boxes[selected].style.display === 'none') selected = null;
        hitAt = -1;
        reset();
    });
});
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        selected = null;
        reset();
    }
});
document.getElementById('wrap').addEventListener('click', () => {
    selected = null;
    reset();
});
