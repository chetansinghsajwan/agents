// Data: reads the ERD JSON and derives the lookup tables every other script uses.

// all query data comes from the JSON in #erd-data (schema: erd.schema.json); the build script fills it
const DATA = JSON.parse(document.getElementById('erd-data').textContent);
const PRELUDE = DATA.prelude ?? ''; // statements the full query needs first, such as DECLARE
const DESC = Object.fromEntries(DATA.nodes.map((n) => [n.id, n.desc ?? '']));
const SQL = Object.fromEntries(DATA.nodes.filter((n) => n.sql).map((n) => [n.id, n.sql]));
// id, kind, column, title, subtitle, fields [name, flag, type, parent fields as node.field]
const E = DATA.nodes.map((n) => [
    n.id,
    n.kind,
    n.col,
    n.title ?? n.id,
    n.subtitle ?? '',
    (n.fields ?? []).map((f) => [f.name, f.flag ?? '', f.type ?? '', f.from ?? []]),
]);
// from, to, kind, condition
const R = DATA.relations.map((r) => [r.from, r.to, r.kind, r.on ?? '']);
document.title = DATA.title + ' ERD';
{
    const h = document.querySelector('h1'),
        sm = document.createElement('small');
    h.textContent = DATA.title;
    sm.textContent = DATA.subtitle ?? '';
    h.append(sm);
}
// node type badge on chips: letter plus the legend colour
const KIND = Object.fromEntries(E.map((e) => [e[0], e[1]]));
const KT = { src: ['S', 'source table'], mid: ['C', 'CTE'], out: ['O', 'output'] };
const TITLE = Object.fromEntries(E.map((e) => [e[0], e[3]]));
