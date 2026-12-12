---
name: tldraw-diagram
description: Draw an engineering diagram (architecture, workflow/flowchart, sequence) on tldraw.com in the user's own tldraw account through Claude in Chrome, following set visual rules, then check it for overlaps and broken arrows. Use for "draw this in tldraw", "make a tldraw diagram of X", "add it to my tldraw".
---

# tldraw diagram

Files in `${CLAUDE_PLUGIN_ROOT}/skills/tldraw-diagram/`: `scripts/draw.js` (`drawDiagram(spec)`),
`scripts/check.js` (`checkDiagram()` → list of problems), `examples/checkout-flow.json` (a full
spec). Tested on tldraw.com, tldraw v5.

## Steps

1. Read the real source (docs, code) first. Write a spec (format below) to the scratchpad.
   Keep it in the user's project only if they ask.
2. Open `https://www.tldraw.com` in a new Claude in Chrome tab, where the user is signed in.
   Not the built-in browser: it has no sign-in, so the board would stay in its local storage.
   If the user is signed out, ask them to sign in. Never type a password.
3. Draw on an empty page only. Add a page (`editor.createPage({id, name})`, then `setCurrentPage`)
   or a new file. Never clear a page that has the user's work on it.
4. Run with `javascript_tool`: the text of `draw.js`, then `check.js`, then
   `[drawDiagram(spec), checkDiagram()]`. Wrap it all in `{ }` so a rerun doesn't throw "already declared".
5. If `checkDiagram()` lists anything, fix the spec (move or widen nodes) and redraw on a new page.
   Then take a screenshot: the check can't see everything (see "What the check misses").
6. Tell the user the file and page name.

## Spec

```json
{ "title": "Shop checkout — order and payment flow", "subtitle": "what it shows, and its source",
  "grid": { "w": 260, "h": 120, "gapX": 120, "gapY": 110 },
  "nodes":  [{ "id": "mail", "col": 5, "row": 3, "kind": "runtime", "text": "Email worker\nsends receipt", "w": 300 }],
  "edges":  [{ "from": "confirm", "to": "mail", "label": "queue email", "line": "async" }],
  "groups": [{ "name": "Payment", "members": ["fraud", "risk", "charge"] }] }
```

- `kind` sets shape, colour, fill and dash together: person, start, process (default), runtime,
  store, decision, guard, approval, external, note. Add a kind in `draw.js` rather than styling
  one node by hand.
- `line`: `flow` (solid, default) or `async` (dashed). `elbow: true` gives a right-angle arrow.
- `groups` become a dashed boundary box with the group name as text inside its top edge.
  Not tldraw frames: a frame's name keeps a fixed size on screen, so when zoomed out it covers
  nearby labels, and no check at one zoom can catch that. The legend is built from the kinds
  and lines used.

## Rules

Hierarchy and scope
- Title says what the diagram shows and its scope; the subtitle names the source. [C4 notation](https://c4model.com/diagrams/notation)
- Always include a legend for shapes, colours and line styles. `draw.js` builds it. [C4 checklist](https://c4model.com/diagrams/checklist)
- One level of abstraction per diagram. A "whole system" request gets architecture and run flow
  as separate frames, not mixed boxes. [C4 FAQ](https://c4model.com/faq)
- Aim for 12 nodes or fewer per frame. Over about 20, split the diagram into pages, one per flow.
  [Simon Brown](https://dev.to/simonbrown/diagramming-distributed-architectures-with-the-c4-model-51cm),
  [BPMN style: ≤10 activities per level](https://www.trisotech.com/bpmn-style-rules/)

Layout
- One main direction. Workflows run left to right along one row (the happy path). Branches
  go down, one row per level. Architecture runs left to right from the user. [Graphviz dot](https://graphviz.org/docs/layouts/dot/)
- Place every node on the grid (`col`, `row`). Don't use free x/y. Equal gaps read as equal
  weight; grouping comes from being close or inside a frame. [NN/g proximity](https://www.nngroup.com/articles/gestalt-proximity/)
- Groups only for real boundaries (a process, a trust boundary, "everything the gate checks").
  Too many borders add clutter. [NN/g common region](https://www.nngroup.com/articles/common-region/)
- No arrow skips over a box. Connect neighbours only: put a return target in the same row or
  column as its source, and stack a second callee below the caller (checkout: "Orders DB" sits
  under "Orders API", so "charge API" reaches the provider without crossing it). Otherwise end
  the edge in a labelled note.

Encoding
- Shape carries meaning: diamond = decision, oval = start/end, ellipse = person, hexagon = gate,
  dashed border = outside system. [Flowchart symbols](https://en.wikipedia.org/wiki/Flowchart),
  [Mermaid shapes](https://mermaid.js.org/syntax/flowchart.html)
- Never use colour alone: every kind also differs by shape, fill or dash. [WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)
- Solid = call / flow, dashed = async or later. Say so in the legend. [Azure diagram guidance](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams)
- One-way arrows only, from the caller to the callee. For two-way traffic draw two arrows. [Azure](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams)
- Label edges with their intent: a verb or protocol ("wake bot", "HTTP + SSE"), never just "uses".
  Leave a single obvious outflow unlabelled. Label decision branches with the answer ("yes / new").
  [C4 notation](https://c4model.com/diagrams/notation), [BPMN style](https://www.trisotech.com/bpmn-style-rules/)
- Box text: a name line, then at most two short lines. Explain acronyms in the box or the subtitle.

Sequence diagrams (no helper yet): lifelines across the top in order of first message, time
runs down, solid arrows for calls, dashed for returns, one scenario per diagram.
[IBM UML 2](https://developer.ibm.com/articles/the-sequence-diagram/)

## tldraw constraints (v5, checked live)

- Labels are `richText`, a TipTap doc: `{type:'doc', content:[{type:'paragraph', content:[{type:'text', text}]}]}`.
  An empty line is `{type:'paragraph'}`. Passing `text` throws "Unexpected property".
  [TLRichText.ts](https://github.com/tldraw/tldraw/blob/v5.7.0/packages/tlschema/src/misc/TLRichText.ts)
- Style values are closed lists. A wrong one throws, e.g. `color: 'purple'`. Colours: black grey
  light-violet violet blue light-blue yellow orange green light-green light-red red white.
  fill: none semi solid pattern fill lined-fill. dash: draw solid dashed dotted none.
  There is no cylinder `geo`.
- Arrows: create the arrow, then `editor.createBindings` for `start` and `end` (arrow is `fromId`).
  Once bound, the arrow's `start`/`end` points are ignored.
  [arrow-shape docs](https://tldraw.dev/sdk-features/arrow-shape)
- **Silent failure:** a binding whose target id doesn't exist is skipped with no error. The
  arrow is left loose. The check counts both ends of every arrow.
- **Silent failure:** duplicate `index` values are accepted. Leave `index` out and let the
  editor assign one. [shape-indexing docs](https://tldraw.dev/sdk-features/shape-indexing)
- Text that doesn't fit makes the box grow (`growY`). Widening the box later does **not**
  clear `growY`: set it to 0 when resizing. Better, size the box (`w`) in the spec first.
  [geo-shape docs](https://tldraw.dev/sdk-features/geo-shape)
- Children of a frame use coordinates relative to the frame; `reparentShapes` keeps page
  positions. Arrows can leave a frame without clipping.
- Wrap drawing in `editor.run(() => …)`: a throw part-way through rolls the whole drawing back.
- `Box.union` changes the box it is called on. `getShapePageBounds` returns the editor's cached
  box, so union into a `clone()`. Mutating the cached box made shapes "overlap" a whole group.
- A frame's name is drawn above its top edge, outside its bounds, at a fixed screen size.
- `.tldr` files are `{tldrawFileFormatVersion: 1, schema, records}`. On open, older schemas
  migrate up and newer ones fail. Draw through the live editor rather than writing `.tldr` by hand.
  [file.ts](https://github.com/tldraw/tldraw/blob/v5.7.0/packages/tldraw/src/lib/utils/tldr/file.ts)

## What the check misses

`checkDiagram()` finds:
- box labels overflowing their box;
- boxes, text and groups overlapping (anything inside a group's boundary is fine);
- loose arrows;
- arrows passing through a box or text they don't connect (sampled every 8px);
- arrow labels on boxes, on text, or on each other;
- arrows running through another arrow's label;
- arrows crossing each other (ignoring the last 30px where arrows meet at a shared box);
- duplicate indexes.

It was tested by planting each kind of problem on a clean board: all were caught, and undoing
them gave an empty list again. It does **not** judge readability (text too small, a crowded
area) or arrows that touch along a shared path. Look at a zoomed screenshot for those.

To test the check itself: `const m = editor.markHistoryStoppingPoint()`, plant a problem, run
`checkDiagram()`, then `editor.bailToMark(m)`.

## Anti-patterns (each one happened here)

- A long curved return arrow across the canvas. An early diagram had two, and each crossed
  three boxes.
- An arrow that skips a column. The checkout example's first draft ran "charge API" through
  "Orders DB"; a bend of -60 was not enough to clear it.
- A legend box too small for its label (overflowed by 20px).
- A frame's name hidden under the legend row, and at 24% zoom running into an arrow label.
- Drawing in a browser that isn't signed in. The board was lost to the user.
- Unlabelled arrows, colour without a legend, double-headed arrows, mixed abstraction levels.
