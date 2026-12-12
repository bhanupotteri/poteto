// Paste into the browser's javascript tool on an empty tldraw.com page, then call
// drawDiagram(spec). Needs window.editor, which tldraw.com exposes. Tested on tldraw v5.
const KINDS = {
  // Each kind differs by shape or line too, so colour is never the only cue (WCAG 1.4.1).
  person:   { geo: 'ellipse',   color: 'blue',         fill: 'semi',    dash: 'solid',  label: 'Person / owner' },
  start:    { geo: 'oval',      color: 'green',        fill: 'semi',    dash: 'solid',  label: 'Start / end' },
  process:  { geo: 'rectangle', color: 'violet',       fill: 'semi',    dash: 'solid',  label: 'Process / service' },
  runtime:  { geo: 'rectangle', color: 'orange',       fill: 'semi',    dash: 'solid',  label: 'Runtime / model' },
  store:    { geo: 'rectangle', color: 'grey',         fill: 'pattern', dash: 'solid',  label: 'Data store' },
  decision: { geo: 'diamond',   color: 'light-violet', fill: 'semi',    dash: 'solid',  label: 'Decision' },
  guard:    { geo: 'hexagon',   color: 'red',          fill: 'semi',    dash: 'solid',  label: 'Gate / check' },
  approval: { geo: 'rectangle', color: 'yellow',       fill: 'solid',   dash: 'solid',  label: 'Needs owner approval' },
  external: { geo: 'rectangle', color: 'green',        fill: 'none',    dash: 'dashed', label: 'Outside system' },
  note:     { geo: 'rectangle', color: 'grey',         fill: 'none',    dash: 'dotted', label: 'Note' },
};
const LINES = { flow: { dash: 'solid', label: 'Call / flow' }, async: { dash: 'dashed', label: 'Async / later' } };

function drawDiagram(spec) {
  const e = window.editor;
  if (e.getCurrentPageShapes().length) throw new Error('page is not empty');
  const rt = t => ({ type: 'doc', content: String(t).split('\n').map(l => l ? { type: 'paragraph', content: [{ type: 'text', text: l }] } : { type: 'paragraph' }) });
  const g = { w: 260, h: 120, gapX: 120, gapY: 110, ...spec.grid };
  const top = 340; // room for title and legend
  const uid = () => Math.random().toString(36).slice(2, 10);
  const B = {};
  e.run(() => {
    e.createShape({ type: 'text', x: 0, y: 0, props: { richText: rt(spec.title), size: 'xl', font: 'sans', autoSize: true } });
    if (spec.subtitle) e.createShape({ type: 'text', x: 0, y: 64, props: { richText: rt(spec.subtitle), size: 's', font: 'sans', autoSize: true } });

    for (const n of spec.nodes) {
      const k = KINDS[n.kind || 'process'];
      if (!k) throw new Error('unknown kind ' + n.kind);
      const id = 'shape:' + n.id + '_' + uid();
      const w = n.w || g.w, h = n.h || g.h;
      const x = n.x ?? n.col * (g.w + g.gapX) + (g.w - w) / 2;
      const y = n.y ?? top + n.row * (g.h + g.gapY) + (g.h - h) / 2;
      e.createShape({ id, type: 'geo', x, y, props: { w, h, geo: k.geo, color: k.color, fill: k.fill, dash: k.dash, size: 's', font: 'sans', richText: rt(n.text) } });
      B[n.id] = id;
    }
    for (const a of spec.edges) {
      if (!B[a.from] || !B[a.to]) throw new Error(`edge ${a.from} -> ${a.to}: unknown node`);
      const id = 'shape:ar_' + uid();
      const p = s => e.getShapePageBounds(s).center;
      e.createShape({ id, type: 'arrow', x: 0, y: 0, props: {
        kind: a.elbow ? 'elbow' : 'arc', start: p(B[a.from]), end: p(B[a.to]), bend: a.bend || 0,
        dash: LINES[a.line || 'flow'].dash, size: 's', font: 'sans', color: 'black', richText: rt(a.label || '') } });
      const nb = (to, terminal) => ({ type: 'arrow', fromId: id, toId: to, props: { terminal, normalizedAnchor: { x: .5, y: .5 }, isExact: false, isPrecise: false } });
      e.createBindings([nb(B[a.from], 'start'), nb(B[a.to], 'end')]);
    }
    // A group is a dashed box with its title as text inside, not a frame: a frame's name keeps a
    // fixed size on screen, so zoomed out it covers more of the canvas and hits nearby labels.
    for (const grp of spec.groups || []) {
      const ids = grp.members.map(m => B[m]);
      if (ids.some(i => !i)) throw new Error('group ' + grp.name + ': unknown member');
      // Box.union changes the box it is called on, and these are the editor's cached bounds.
      const bs = ids.map(i => e.getShapePageBounds(i)), r = bs.slice(1).reduce((a, b) => a.union(b), bs[0].clone());
      const pad = 30, head = 44, gid = 'shape:group_' + uid();
      e.createShape({ id: gid, type: 'geo', x: r.x - pad, y: r.y - pad - head, meta: { boundary: true }, props: {
        w: r.w + 2 * pad, h: r.h + 2 * pad + head, geo: 'rectangle', color: 'grey', fill: 'none', dash: 'dashed', size: 's', richText: rt('') } });
      e.createShape({ type: 'text', x: r.x - pad + 16, y: r.y - pad - head + 10, props: { richText: rt(grp.name), size: 's', font: 'sans', autoSize: true } });
      e.sendToBack([gid]);
    }
    // Legend: only the kinds and line styles this diagram uses.
    if (spec.groups?.length) KINDS.group = { geo: 'rectangle', color: 'grey', fill: 'none', dash: 'dashed', label: 'Group' };
    const used = [...new Set(spec.nodes.map(n => n.kind || 'process').concat(spec.groups?.length ? ['group'] : []))];
    const lines = [...new Set(spec.edges.map(a => a.line || 'flow'))];
    let lx = 0;
    for (const k of used) {
      const s = KINDS[k];
      e.createShape({ type: 'geo', x: lx, y: 120, props: { w: 180, h: 80, geo: s.geo, color: s.color, fill: s.fill, dash: s.dash, size: 's', font: 'sans', richText: rt(s.label) } });
      lx += 200;
    }
    for (const l of lines) {
      e.createShape({ type: 'arrow', x: lx, y: 160, meta: { legend: true }, props: { start: { x: 0, y: 0 }, end: { x: 120, y: 0 }, dash: LINES[l].dash, size: 's', font: 'sans', richText: rt(LINES[l].label) } });
      lx += 170;
    }
  });
  e.zoomToFit();
  return e.getCurrentPageShapes().length;
}
