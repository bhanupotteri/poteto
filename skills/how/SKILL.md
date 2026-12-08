---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains architecture and runtime flow. Use why for motivation."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/how; adapted for Claude Code -->

# How

Answer "how does X work?" at the level of a senior engineer onboarding onto a subsystem. Enough for a working mental model, not annotated source.

## 1. Size the question

If the scope is unclear, state your reading in one line and go. The user can redirect.

- **Simple**: one module, one utility, one function. Go to step 2b.
- **Complex**: a subsystem across files or services, a cross-cutting feature, a full overview. Go to step 2a.

When in doubt, take the simple path.

## 2a. Explore (complex only)

Split the question into 2 to 4 angles, each a distinct slice of the subsystem. Launch all explorers in one message:

- Agent `subagent_type: "Explore"`, `model: "sonnet"`
- Prompt: `references/explorer-prompt.md` with the question and its angle filled in

Then go to step 3.

## 2b. Explain directly (simple only)

Launch one agent that explores and explains in one pass:

- Agent `subagent_type: "general-purpose"`, `model: "opus"`, told it is read-only (no edits, no commands that change state)
- Prompt: `references/explainer-prompt.md` without the explorer-findings section

Go to step 4.

## 3. Synthesize (complex only)

When every explorer is back, launch one explainer: same config as 2b, prompt from `references/explainer-prompt.md` with every explorer's findings pasted in.

## 4. Present

Show the explainer's output. Light edits for clarity or conversation context are fine. Don't substantially rewrite it.

Sections, dropping any that don't apply: Overview, Key Concepts, How It Works, Where Things Live, Gotchas.
