// Chips: labels on links that lead off screen, so a connected node can be reached in one click.

// while a node is pinned, every link whose other end is off screen gets a chip with that node's name,
// placed where the link leaves the view; clicking the chip jumps there
const chips = document.createElement('div');
stage.appendChild(chips);
let hovered = null;
function updateChips() {
    chips.replaceChildren();
    const cur = selected ?? hovered; // pinned node, else the hovered one
    if (!cur) return;
    const v = viewRect();
    // keep chips clear of the status line at the bottom and of the side panel while it is open
    v.b -= info.offsetHeight + 20;
    if (document.getElementById('main').classList.contains('side-open'))
        v.l += document.getElementById('side').offsetWidth + 24;
    const seen = (id, m = 0) => {
        const P = pos[id],
            h = boxes[id].offsetHeight;
        return P.x + W > v.l + m && P.x < v.r - m && P.y + 20 > v.t && P.y + Math.min(h, 40) < v.b;
    };
    const inner = (x, y) => x > v.l + 90 && x < v.r - 90 && y > v.t + 18 && y < v.b - 18;
    const placed = new Set();
    const addChip = (id, x, y, arrow, ec) => {
        if (placed.has(id)) return; // one chip per node
        placed.add(id);
        const c = document.createElement('button');
        c.className = 'chip';
        c.style.cssText = `left:${x}px;top:${y}px;--ec:${ec}`;
        const [letter, kindName] = KT[KIND[id]];
        const badge = `<span class="kt" style="--kc:var(--c-${KIND[id]})">${letter}</span>`;
        c.innerHTML =
            arrow === '→' ? `${badge}<span></span>${arrow}` : `${arrow}${badge}<span></span>`;
        c.querySelector('span:not(.kt)').textContent = TITLE[id];
        c.title = `Jump to ${TITLE[id]} (${kindName})`;
        c.addEventListener('click', (e) => {
            e.stopPropagation();
            jumpTo(id);
        });
        // leaving a chip ends a hover preview, unless the mouse goes back to a node or another chip
        c.addEventListener('mouseleave', (e) => {
            if (e.relatedTarget?.closest?.('.box, .chip')) return;
            hovered = null;
            if (!selected) reset();
        });
        chips.appendChild(c);
    };
    // every link of the node that crosses the view gets a chip, at the view edge, for each end that is off screen;
    // this includes the node itself, so it can be found again after scrolling away
    for (const r of paths) {
        if (r.p.style.display === 'none' || !r.g || (r.a !== cur && r.b !== cur)) continue;
        const [x1, y1, dx, x2, y2] = r.g;
        const at = (t) => {
            const u = 1 - t;
            return [
                u * u * u * x1 +
                    3 * u * u * t * (x1 + dx) +
                    3 * u * t * t * (x2 - dx) +
                    t * t * t * x2,
                u * u * u * y1 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y2,
            ];
        };
        const pts = [];
        for (let i = 0; i <= 120; i++) {
            const p = at(i / 120);
            if (inner(...p)) pts.push(p);
        }
        if (!pts.length) continue;
        if (!seen(r.a, 60)) addChip(r.a, ...pts[0], '←', `var(--${r.kind})`);
        if (!seen(r.b, 60)) addChip(r.b, ...pts.at(-1), '→', `var(--${r.kind})`);
    }
    // no link of an off-screen node crosses the view: point back to it from the nearest view edge
    if (!placed.has(cur) && !seen(cur)) {
        const P = pos[cur],
            cx = P.x + W / 2,
            cy = P.y + 20;
        const x = Math.min(Math.max(cx, v.l + 90), v.r - 90),
            y = Math.min(Math.max(cy, v.t + 18), v.b - 18);
        const ddx = cx - x,
            ddy = cy - y;
        const arrow = Math.abs(ddx) >= Math.abs(ddy) ? (ddx < 0 ? '←' : '→') : ddy < 0 ? '↑' : '↓';
        addChip(cur, x, y, arrow, 'var(--sel)');
    }
    // spread overlapping chips: push down in y order, then pull back up from the bottom of the view
    const cs = [...chips.children].map((c) => ({
        c,
        x: parseFloat(c.style.left),
        y: parseFloat(c.style.top),
        w: c.offsetWidth,
        h: c.offsetHeight,
    }));
    const clash = (a, b) =>
        Math.abs(a.x - b.x) < (a.w + b.w) / 2 + 6 && Math.abs(a.y - b.y) < (a.h + b.h) / 2 + 4;
    cs.sort((a, b) => a.y - b.y);
    for (let i = 0; i < cs.length; i++)
        for (let j = 0; j < i; j++)
            if (clash(cs[i], cs[j])) {
                cs[i].y = cs[j].y + (cs[i].h + cs[j].h) / 2 + 4;
                j = -1;
            }
    for (let i = cs.length - 1; i >= 0; i--) {
        cs[i].y = Math.min(cs[i].y, v.b - cs[i].h / 2 - 6);
        for (let k = cs.length - 1; k > i; k--)
            if (clash(cs[i], cs[k])) {
                cs[i].y = cs[k].y - (cs[i].h + cs[k].h) / 2 - 4;
                k = cs.length;
            }
    }
    cs.forEach((o) => {
        // the anchor points only stay 90px inside the view and the spread can push chips past the top,
        // so keep each whole chip on screen
        o.c.style.top = Math.max(o.y, v.t + 18) + 'px';
        o.c.style.left = Math.min(Math.max(o.x, v.l + 32 + o.w / 2), v.r - o.w / 2) + 'px';
    });
}
let chipFrame = 0;
const queueChips = () => {
    cancelAnimationFrame(chipFrame);
    chipFrame = requestAnimationFrame(updateChips);
};
document.getElementById('wrap').addEventListener('scroll', queueChips);
addEventListener('resize', queueChips);
