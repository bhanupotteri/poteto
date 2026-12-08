# Improve report (HTML)

One self-contained file, opened in the browser. The only external scripts allowed: Tailwind CDN and the Mermaid ESM import. No app code.

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><title>Improve — {{repo}}</title>
<script src="https://cdn.tailwindcss.com"></script>
<script type="module">import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"; mermaid.initialize({ startOnLoad: true, theme: "neutral" });</script>
</head><body class="bg-stone-50 text-slate-900 font-sans"><main class="max-w-5xl mx-auto px-6 py-12 space-y-12">…</main></body></html>
```

**Header.** Repo, scope, date, and a legend: solid box = module, red arrow = a leak between modules, thick dark box = the merged module after the change. Then a "Words used" box defining, once, in one plain line each: *shallow module* (its interface is nearly as big as its code), *pass-through layer*, *deletion test*. No intro paragraph.

**One card per finding** (`<article>`):
- Title naming the change ("Fold the session store wrapper into eventlog").
- Badges: strength (Strong = emerald, Worth exploring = amber, Speculative = slate) and the estimated removal ("−120 lines, −2 files").
- Files, monospaced, with `file:line`.
- **Before / after diagram**, side by side, about 320px tall. The diagram carries the card; if it needs a paragraph, redraw it. Pick the pattern that fits, and vary them:
  - Mermaid `flowchart` for call flow ("handler → wrapper → store → db"), leaks styled red.
  - Stacked bands for layers a call passes through: before, five thin bands doing nothing; after, one thick band.
  - Two rectangles per module (interface vs code): before, nearly equal (shallow); after, short interface, tall code.
  - A call tree collapsing into one box, the old calls faded inside it.
- Problem: one sentence. Change: one sentence. Wins: bullets of at most 6 words ("one place to test", "delete 3 wrappers").
- ADR warning, if any, in an amber box: "contradicts ADR-0007, worth reopening because …".

**Top recommendation.** One larger card: which to do first, one sentence why, link to its card.

**Writing.** Simplified Technical English, as in poteto-mode's house rules. No hedging, no "worth noting". Don't write "cleaner" or "easier to maintain"; say what gets smaller or what stops moving between files.
