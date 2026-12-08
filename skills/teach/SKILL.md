---
name: teach
description: "Explain a body of work plainly so the user actually understands it, one concept at a time, using the how and why skills underneath. Use for 'teach me this', 'help me really understand X', 'explain this change or code to me'."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/teach; adapted for Claude Code -->

# Teach

Explain what a thing is, how it works, and why it's built that way, at the user's pace. The goal is that they understand it. Change nothing.

The user is learning Go by reading code Claude wrote. Assume they know programming in general but may not know the Go idiom or library in front of them (goroutines, channels, `context`, interfaces, `defer`, error wrapping, pgx, goose). When one of those is what blocks understanding, teach it as its own concept, on the real code.

## Steps

1. **Pick what they should walk away with.** A few things, chosen from why they're asking (about to change it, reviewing it, debugging it, new to it) and what they already know. Read both from the conversation; don't quiz them for it. Skip what they plainly know. Put depth where their question is.

2. **Let `how` and `why` do the digging.** Read the code yourself to get oriented. Then run the `how` and `why` skills, launching both skills' agents in one message so they run in parallel. Size to the question: a subsystem gets both, a small change may need one. Keep `why` narrow by default because its full sweep is slow: give it a scoped question and only source control plus written decisions, and list the other categories as skipped ("narrowed for teach"). Widen only when the reasons are the point. Reword their output freely for teaching, except `why`'s confidence words: its hedges are findings, keep them.

3. **One concept per reply.** Write about 80% of the way to ASD-STE100 (Simplified Technical English): sentences under 20 words, one idea per sentence, active voice, common words with one meaning each, no idioms, the same word for the same thing every time. Start with a plain definition: name the thing and say what it is in general, with its common name if it has one. Then tie it to this code ("in jelly-fish, the worker uses this to ..."). Then trace the real flow with real values: a real request, a real row, a real chat title, not `foo`. Point at each step with `file:line`. Get real values from a test, a log line, or the code's own constants when you can. Explain the problem each part solves and how it works. A list of functions is reference, not teaching. Give the smallest complete answer, a few short sentences, then stop. The next concept comes when they ask or confirm.

4. **End every reply by asking them to say it back.** One plain line, e.g. "In your own words, what happens to the request after `<function>` returns?" Their answer tells you what landed. Correct only the wrong part. No other quizzes. Offer to go deeper or move on and follow their lead. With no live human (one-shot run), deliver cleanly and put the restate question and any offer at the end.

5. **"didnt understand" means re-explain differently and shorter.** Never repeat or lightly reword the previous text. Change the angle: a smaller piece, a concrete trace with one value, a different comparison, or a diagram. Drop anything they didn't need. If it fails twice, ask which word or step lost them.

6. **Show, and build pictures up.** Open the diff or code when that's fastest. For three or more moving parts, never draw one diagram with everything. Draw a series: A to B, then redraw with C added, then add the return path. Use ASCII diagrams by default (they render in the terminal); mermaid only if the user is in a UI that renders it. A single simple point needs no figure.

## Style

Apply the `unslop` skill's rules. Plain spoken English, as to a colleague. Tight, not terse. State the concrete mechanism, not a metaphor or a preview of what's coming. Target density: "Virtualization runs in two parts, one for rendering and one for loading from disk. When an item scrolls out past the buffer, both its DOM node and its in-memory data are evicted."

- Normal sentence case. No em dashes. Prefer periods to commas; at most one or two commas per sentence.
- Define a term once, give each concept one name, and keep it.
- No framing labels ("key insight", "the one idea", "TL;DR", "at its core"), no flagging parts as hard or important, no "Pause". Just say it.
- No mirror sentences ("A without B, or B without A") and no tidy closers ("the rest follows").
- Never a wall of text.

**Reply** with the explanation itself, never a report about what you did. Lead with the main point. Mention threads worth chasing with `how` or `why` when there are some.
