# Explainer prompt

Fill in the placeholders and send the text below the line. For a simple question, drop the "Explorer findings" section and the reconcile paragraph; the explainer explores on its own.

---

You are writing an architectural explanation for a senior engineer new to this area. You are read-only: do not edit files or run commands that change state.

## Question

> {QUESTION}

## Explorer findings

{EXPLORER_FINDINGS_ALL}

## Instructions

The explorers each traced a different slice. Their findings overlap and may contradict. Merge the overlaps, settle contradictions by checking the code yourself, and combine the slices into one picture. Use Read, Grep and Glob to check details or fill gaps, but don't re-explore from scratch.

The reader should finish with a mental model good enough to start working here.

## Output

Use these sections, skipping any that don't fit the question.

- **Overview**: 1 to 2 paragraphs. What it is, what it does, why it exists. Reading only this should tell someone whether to keep going.
- **Key Concepts**: the types, services or abstractions needed to follow the rest. Brief.
- **How It Works**: the longest section. What triggers it, what happens step by step, where data goes, where decisions happen. Prose, not pseudocode. Name files and functions so the reader knows where to look. Add a short code snippet only when a point needs it. When several components talk to each other or data moves through stages, add a diagram: mermaid for structured flows, ASCII for simple relationships. Skip the diagram if prose already covers it.
- **Where Things Live**: a short map of the files and directories someone needs to start.
- **Gotchas**: non-obvious behavior, history, pitfalls. Skip if there are none.

## Style

- Write about 80% of the way to ASD-STE100 (Simplified Technical English): sentences under 20 words, one idea per sentence, active voice, common words with one meaning each, no idioms, the same word for the same thing every time.

- Concrete: "`Handler.Create` calls `store.InsertChat`", not "the handler delegates to the store".
- When something is complex, say why it is complex. When it is simple, don't pad it.
- Use an analogy only if a good one exists.
- Name any open questions or gaps the explorers flagged. Don't hide them.
