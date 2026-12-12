---
name: prompt-upgrade
description: Rewrite a casual engineering request into a sharp, verifiable prompt (Build/Fix or Audit/Review), show it, and run it here on approval. For a paste-ready prompt to hand to another agent, use opus-prompt.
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

Rewrite this request into a sharp, verifiable engineering prompt: **$ARGUMENTS**
If empty, reply `Run /prompt-upgrade <request>` and stop.

This turn only rewrites. Make no edits, run no commands, and spawn no subagents. Read a file only if the request explicitly names it.

## 1. Size to the ask (strict)

Match prompt weight to task size—never pad a small ask with boilerplate:
- **Small ask** (1–2 files, quick fix, targeted check): **4–8 lines max.** One tight paragraph or 3–4 bullets. No headers.
- **Large ask** (multi-file change, refactor, full audit): **10–20 lines max.** Compact bullets only.

## 2. Mode

- **Build/Fix:** asks for a change. Require one concrete before/after check (test, build, or repro command) with raw output.
- **Audit/Review:** asks for findings. Read-only until approved; every finding needs `file:line` + concrete evidence (command output or minimal repro). Drop nitpicks.
- **Both ("review and fix X"):** Audit first; stop at approval before fixing.

## 3. Rules

1. **Upgrade concepts, don't paraphrase.** Do NOT do lazy synonym swaps ("fix" → "resolve", "check" → "verify"). Replace vague descriptions with exact engineering concepts that constrain the implementation (up to 3 terms). Examples of real upgrades:
   - "don't run twice / safe to retry" → **idempotent**
   - "handle bad data at the start" → **fail-fast boundary validation**
   - "slow under load" → **hot-path allocations / lock contention / p95 latency**
   - "don't break callers" → **preserve backward compatibility / contract**
   - "silent failure" → **swallowed error / explicit error propagation**
2. **No invented specifics.** Only name paths, symbols, or commands present in the request or a named file. For anything unknown, tell the agent to locate it first.
3. **Keep it tight.** Include only constraints that actually change how the agent executes. Skip generic "don't cheat" lectures—requiring raw command output already enforces honesty.

## Output

1. The rewritten prompt in one fenced block. No preamble.
2. `Terms:` one line per upgraded concept from Rule 1 (`Term — what it enforces here`). Omit if none were genuinely needed.
3. `Run this?` and stop. On yes, execute the fenced prompt as written.
