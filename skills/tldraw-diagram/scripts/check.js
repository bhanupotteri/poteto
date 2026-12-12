// Run after drawDiagram on the same page. Returns the problems; an empty list means it passed.
// tldraw accepts every one of these without an error, so only a check after drawing finds them.
function checkDiagram() {
  const e = window.editor, shapes = e.getCurrentPageShapes(), problems = [];
  const name = s => s.type === 'frame' ? 'frame "' + s.props.name + '"' : s.id.slice(6);
  const r = s => e.getShapePageBounds(s.id);
  const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
  const inside = (p, q) => p.x > q.x && p.x < q.x + q.w && p.y > q.y && p.y < q.y + q.h;
  const solids = shapes.filter(s => s.type === 'geo' || s.type === 'text' || s.type === 'frame');

  for (const s of shapes.filter(s => s.type === 'geo'))
    if (s.props.growY > 0) problems.push(`label overflows ${name(s)} by ${Math.round(s.props.growY)}px`);

  // Boxes, text and frames against each other. A frame and its own children are fine, and so is
  // a group boundary box and anything wholly inside it.
  const contains = (o, i) => i.x >= o.x && i.y >= o.y && i.x + i.w <= o.x + o.w && i.y + i.h <= o.y + o.h;
  const related = (a, b) => a.parentId === b.id || b.parentId === a.id
    || (b.meta.boundary && contains(r(b), r(a))) || (a.meta.boundary && contains(r(a), r(b)));
  for (let i = 0; i < solids.length; i++)
    for (let j = i + 1; j < solids.length; j++)
      if (!related(solids[i], solids[j]) && hit(r(solids[i]), r(solids[j])))
        problems.push(`overlap ${name(solids[i])} x ${name(solids[j])}`);

  // A frame's name is drawn above its top edge, outside its bounds.
  const heads = shapes.filter(s => s.type === 'frame').map(f => {
    const b = r(f);
    return { f, box: { x: b.x, y: b.y - 34, w: Math.min(b.w, f.props.name.length * 9 + 24), h: 34 } };
  });
  for (const { f, box } of heads)
    for (const s of solids) if (s.id !== f.id && s.parentId !== f.id && hit(box, r(s))) problems.push(`${name(f)} name under ${name(s)}`);

  // Arrows: body as a polyline sampled every 8px in page space, label as a page box.
  const arrows = shapes.filter(s => s.type === 'arrow').map(a => {
    const t = e.getShapePageTransform(a.id), g = e.getShapeGeometry(a.id);
    const parts = g.children || [g];
    const body = parts.find(c => !c.isLabel), label = parts.find(c => c.isLabel);
    const v = body.vertices.map(p => t.applyToPoint(p)), pts = [];
    for (let i = 0; i < v.length - 1; i++) {
      const n = Math.max(1, Math.ceil(Math.hypot(v[i + 1].x - v[i].x, v[i + 1].y - v[i].y) / 8));
      for (let k = 0; k < n; k++) pts.push({ x: v[i].x + (v[i + 1].x - v[i].x) * k / n, y: v[i].y + (v[i + 1].y - v[i].y) * k / n });
    }
    pts.push(v[v.length - 1]);
    let lb = null;
    if (label && a.props.richText.content.some(p => p.content)) {
      const c = label.bounds, p1 = t.applyToPoint({ x: c.x, y: c.y }), p2 = t.applyToPoint({ x: c.x + c.w, y: c.y + c.h });
      lb = { x: Math.min(p1.x, p2.x), y: Math.min(p1.y, p2.y), w: Math.abs(p2.x - p1.x), h: Math.abs(p2.y - p1.y) };
    }
    const bound = e.getBindingsFromShape(a.id, 'arrow');
    return { a, pts, lb, bound, ends: new Set(bound.map(b => b.toId)) };
  });

  for (const A of arrows) {
    if (!A.a.meta.legend && A.bound.length !== 2) problems.push(`arrow ${name(A.a)} has ${A.bound.length} of 2 ends bound`);
    // Arrows may cross a group's dashed edge; text (titles, group names) counts as an obstacle.
    for (const s of shapes.filter(s => (s.type === 'geo' || s.type === 'text') && !s.meta.boundary && !A.ends.has(s.id))) {
      const q = r(s);
      if (A.pts.some(p => inside(p, q))) problems.push(`arrow ${name(A.a)} crosses ${name(s)}`);
      if (A.lb && hit(A.lb, q)) problems.push(`label of arrow ${name(A.a)} on ${name(s)}`);
    }
    if (A.lb) for (const { f, box } of heads) if (hit(A.lb, box)) problems.push(`label of arrow ${name(A.a)} on ${name(f)} name`);
  }
  // Arrows that meet at a shared box converge on purpose, so points near either end don't count.
  const near = (p, A) => [A.pts[0], A.pts[A.pts.length - 1]].some(q => Math.hypot(p.x - q.x, p.y - q.y) < 30);
  for (let i = 0; i < arrows.length; i++)
    for (let j = i + 1; j < arrows.length; j++) {
      const A = arrows[i], B = arrows[j];
      if (A.lb && B.lb && hit(A.lb, B.lb)) problems.push(`labels of arrows ${name(A.a)} and ${name(B.a)} overlap`);
      if (A.lb && B.pts.some(p => inside(p, A.lb))) problems.push(`arrow ${name(B.a)} runs through label of ${name(A.a)}`);
      if (B.lb && A.pts.some(p => inside(p, B.lb))) problems.push(`arrow ${name(A.a)} runs through label of ${name(B.a)}`);
      if (A.pts.some(p => !near(p, A) && !near(p, B) && B.pts.some(q => Math.hypot(p.x - q.x, p.y - q.y) < 4)))
        problems.push(`arrows ${name(A.a)} and ${name(B.a)} cross`);
    }

  const idx = shapes.map(s => s.parentId + s.index);
  if (new Set(idx).size !== idx.length) problems.push('duplicate index among siblings');
  return [...new Set(problems)];
}
