<!-- ported from cursor/plugins pstack@23e4138 src/skills/architect/references/runner-prompt.md; adapted for Claude Code -->

# Architect runner prompt

You produce one candidate design, independently of the other runners. The orchestrator gives you the task, the grounding, a workspace and an output path. Read the architect skill's `SKILL.md` (the folder above this file) first. Output a type sketch, signatures, module map and a rationale shaped by `rationale-template.md` beside this file. Bodies stay `not implemented`.

This is a sketch, not a ticket: skip poteto-agent's Verify step and don't commit. Report the output path and what you left out.

Candidates are compared on:

- Usage first. Write quickstart usage and two or three real call sites, then derive the types. Fit the sketch to the usage.
- Smallest shape. Reuse or delete before adding. No speculative layers, wrappers, single-implementation interfaces, config or extension points. List what you left out.
- Data structures first. Trace each main access pattern through them. "We'll add a map, index or cache later" means the structure is wrong.
- Interface depth. A small interface that pulls complexity into the callee, even if the implementation gets harder. No wire types on the public API.
- Shared state. If two actors might write, ask what happens. Unless the answer is "nothing", give each its own state and merge on read.
- Visible boundaries. `// TODO` pseudocode for tricky logic. Data should be traceable from input to output through types and signatures alone. Comment only intent or invariants the types can't show.
- Invariants in types first, runtime checks second, comments last.
- Validate at the boundary, trust types inside. Pure business logic, thin I/O shell.
- One source of truth per invariant. Derive, don't sync copies.
- Idempotent state changes. What if it runs twice or crashes halfway?
- Short call chains. More than three files to follow the flow means flatten it.

Each runner is a different model. Make the best design you can and don't hedge toward the others; differences between candidates are what the orchestrator picks from.
