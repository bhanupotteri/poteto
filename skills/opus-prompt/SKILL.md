---
name: opus-prompt
description: Turn raw thoughts, a task or a workflow into a ready-to-paste prompt for an Opus 5.5 agent (Claude Code or a Reef Bot), with a clear finish line, autonomy rules and fixed wrap-up headings. Use for "write a prompt for", "make this an Opus prompt", "prompt for this slice/ticket", or /opus-prompt.
---

# Opus prompt

Turn what the user gives you (a thought, a task, a ticket, a slice, a workflow) into one prompt an
Opus 5.5 agent can run to the end without check-ins. Output only the prompt, in one fenced markdown
block, ready to paste.

## Before writing

- Read what the user pointed at (ticket, file, design doc section) so the prompt names real paths,
  commands and acceptance lines, not placeholders.
- If the finish line has two real readings, ask one question. Otherwise decide and write.

## Rules for the prompt

1. **Done first.** A `### Definition of Done` section with an unambiguous finish line: checks the agent
   can run and observe (commands, outputs, files, MRs), not "works well".
2. **No reasoning padding.** Drop "think carefully", "take your time", "step by step" and similar. Opus
   reasons on its own.
3. **Local state.** For multi-step work, tell the agent to track progress in a local `TASKS.md` (or its
   own task list), not by opening remote tickets.
4. **Autonomy.** The agent continues without pausing for check-ins unless fully blocked. Status notes go
   alongside the next action, never as a separate message that waits for a reply.
5. **Sub-agents, only when the work is large** (a whole slice, a repo-wide refactor): the orchestrator
   splits the work and dispatches scoped pieces to isolated sub-agents (Sonnet 5.5, high or medium
   effort), each testing only its own diff; the orchestrator integrates and runs the full checks.
6. **Wrap-up headings.** The prompt ends by telling the agent to finish with exactly these three:
   **Blocked on me**, **Changed**, **Found**.
7. Keep the user's constraints (repo rules, branches, what not to touch) and nothing they did not ask for.
   Short beats thorough: every line should change the agent's behaviour.

## Prompt shape

````markdown
[Context: goal, repo or files, links. Only what the agent cannot find itself.]

### Execution Workflow
1. ...
2. ...

### Autonomy Rules
- Continue automatically without pausing for check-ins unless completely blocked.
- Put status notes alongside your next action, not as separate messages.
- Track progress in TASKS.md. [only for multi-step work]
- [Sub-agent rule, only for large work]

### Definition of Done
The task is finished when:
- ...
- ...

End your run with these exact headings:
- **Blocked on me**: decisions or approvals only the user can give
- **Changed**: files, branches, MRs or tickets completed
- **Found**: edge cases and follow-ups
````

After the block, add nothing unless an assumption you made needs the user's eye; then one line.
