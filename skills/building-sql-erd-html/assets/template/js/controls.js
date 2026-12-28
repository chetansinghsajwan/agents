// Controls: theme, sidebar, wrap and copy buttons, drag to pan the chart, drag to resize the SQL window.

const btn = document.getElementById('theme');
// sidebar with title, legend and theme; collapsed on load
const sideBtn = document.getElementById('sidetg');
sideBtn.innerHTML = ICON.side;
sideBtn.onclick = () =>
    sideBtn.setAttribute(
        'aria-expanded',
        document.getElementById('main').classList.toggle('side-open'),
    );
const wrapBtn = document.getElementById('dwrap');
wrapBtn.innerHTML = ICON.wrap + 'Wrap';
function setWrap(on) {
    document.getElementById('drawer').classList.toggle('wrap', on);
    wrapBtn.classList.toggle('on', on);
    wrapBtn.setAttribute('aria-pressed', on);
    localStorage.setItem('erd-wrap', on ? '1' : '0');
}
wrapBtn.onclick = () => setWrap(!wrapBtn.classList.contains('on'));
const copyBtn = document.getElementById('dcopy');
copyBtn.innerHTML = ICON.copy + 'Copy';
copyBtn.onclick = () => {
    navigator.clipboard.writeText(dsql.dataset.raw);
    copyBtn.innerHTML = ICON.check + 'Copied';
    setTimeout(() => (copyBtn.innerHTML = ICON.copy + 'Copy'), 1200);
};
function setTheme(t) {
    document.documentElement.dataset.theme = t;
    btn.innerHTML = t === 'dark' ? ICON.sun + 'Light' : ICON.moon + 'Dark';
    localStorage.setItem('erd-theme', t);
}
btn.onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
// left-button drag pans the chart; a move under 4px still counts as a click (pin / unpin)
const wrap = document.getElementById('wrap');
let drag = null,
    panned = false;
wrap.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    drag = { x: e.clientX, y: e.clientY, l: wrap.scrollLeft, t: wrap.scrollTop };
    panned = false;
});
addEventListener('pointermove', (e) => {
    if (!drag) return;
    const dx = e.clientX - drag.x,
        dy = e.clientY - drag.y;
    if (!panned && Math.hypot(dx, dy) < 4) return;
    panned = true;
    wrap.classList.add('panning');
    wrap.scrollLeft = drag.l - dx;
    wrap.scrollTop = drag.t - dy;
});
addEventListener('pointerup', () => {
    drag = null;
    wrap.classList.remove('panning');
});
wrap.addEventListener(
    'click',
    (e) => {
        if (panned) {
            e.stopPropagation();
            panned = false;
        }
    },
    true,
);
// drag the left edge of the SQL window to resize it; the width is remembered
const main = document.getElementById('main'),
    grip = document.getElementById('grip');
const setDw = (w) => {
    main.style.setProperty('--dw', w + 'px');
    fitStage();
    queueChips();
};
grip.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    grip.setPointerCapture(e.pointerId);
    grip.classList.add('on');
    let dw = 0;
    const move = (ev) => {
        const box = main.getBoundingClientRect();
        dw = Math.round(Math.max(320, Math.min(box.right - ev.clientX - 16, box.width - 160)));
        setDw(dw);
    };
    const up = () => {
        grip.removeEventListener('pointermove', move);
        grip.classList.remove('on');
        if (dw) localStorage.setItem('erd-dw', dw);
    };
    grip.addEventListener('pointermove', move);
    grip.addEventListener('pointerup', up, { once: true });
});
