// Start-up: restores saved settings and draws the page. Loaded last, after every definition.

setWrap(localStorage.getItem('erd-wrap') !== '0'); // on by default
setTheme(
    localStorage.getItem('erd-theme') ||
        (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
);
layout();
clearSql();
const savedDw = +localStorage.getItem('erd-dw');
if (savedDw >= 320) setDw(savedDw);
