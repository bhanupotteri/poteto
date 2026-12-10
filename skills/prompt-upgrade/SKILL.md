---
name: prompt-upgrade
description: Rewrite a casual engineering request into a strict, verifiable prompt (Build/Fix or Audit/Review), show it, and run it here on approval. For a paste-ready prompt to hand to another agent, use opus-prompt.
argument-hint: "[rough task or audit request]"
disable-model-invocation: true
disallowed-tools:
  - Edit
  - Write
  - NotebookEdit
  - Bash
  - Agent
  - Grep
  - Glob
---

Rewrite this request into a strict, verifiable engineering prompt: **$ARGUMENTS**
If it is empty, say "Run /prompt-upgrade <request>" and stop.

This turn only rewrites. Start no run, pick no playbook, change nothing. Read a file only if the
request names it.

## Mode

- **Build/Fix**: the request asks for a change.
- **Audit/Review**: the request asks for findings.
- Both ("review and fix X"): Audit first, ending at the approval gate; the fix is a later prompt.

## Rules

1. **Keep the ask.** Keep every constraint the user gave. Add no requirement they did not imply.
2. **No invented specifics.** Name only paths, commands and tests found in the request or a named
   file. Anything else becomes an instruction to find it and print it before relying on it.
3. **Upgrade vocabulary.** Replace vague phrasing with precise engineering terms (systems, compilers,
   SRE, testing/evals) that remove ambiguity. At most 3 new terms.
4. **Block the shortcuts.** Name the 2–3 easiest ways to fake done on this task (skip, retry or
   weaken a test; edit the test instead of the code; claim without running; "probably" findings) and
   forbid each one.

## Mode constraints

- **Build/Fix:** a check that fails before the change and passes after (test, type check or
  command), with raw output, not a summary. A scope lock: the files or area that may change, and
  what must not.
- **Audit/Review:** read-only until the user approves fixes. Send the search to a read-only `Explore`
  subagent so its noise stays out of the main context. Every finding has `file:line` plus a command
  output or a one-line change that shows it; drop nitpicks. Each fix it recommends is a test, lint or
  script that fails today, not a new rule in a doc.

## Output

1. The rewritten prompt in one fenced block, at most 25 lines. No preamble, no checklist the
   user did not ask for.
2. `Terms added:` one line per term from rule 3, as `Term: plain meaning (why it helps here)`. Omit
   if none.
3. `Run this?` and stop. On yes, run the prompt as written.
