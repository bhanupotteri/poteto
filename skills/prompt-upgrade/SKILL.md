---
name: prompt-upgrade
description: Rewrite a casual request into a scannable prompt with labelled bullets, real file names, a target design and named deliverables, then run it here on approval or hand it to another session.
argument-hint: "[rough task or audit request]"
disable-model-invocation: true
disallowed-tools:
  - Edit
  - Write
  - NotebookEdit
  - Agent
---

Rewrite this request into a sharp, verifiable engineering prompt: **$ARGUMENTS**
If empty, reply `Run /prompt-upgrade <request>` and stop.

This turn only rewrites. Start no run, change nothing, and do not start the task itself.

## 1. Look before you write

Spend at most 8 quick read-only lookups (Grep, Glob, Read, `gh issue view`, `git log`) to replace vague words with the real names: files, functions, tables, commands, issue contents. Use what this session already knows first. Name only what you saw. For the rest, tell the agent to locate it.

## 2. Shape

- **First line:** mode, goal and where to stop, in one sentence. Example: "Read-only audit (`SELECT` only on `dev`): design X. Stop for approval before implementing."
- **Then flat bullets**, each opening with a bold label that says what it covers: `- **Cutover watermark:** …`. One idea per bullet. Put real names in backticks. No nested step lists, no background paragraph.
- **Last bullets are the deliverables**, each naming its columns or parts.
- **Size:** small ask (1–2 files) at most 80 words, no labels. Large ask at most 300 words. If this session holds the context, write only what is new.

## 3. Content

1. **Name the risk or the pattern, not the topic.** Turn each vague worry into the engineering concept that constrains the work: "don't run twice" → **idempotent**; "bad data" → **fail-fast boundary validation**; "breaks callers" → **backward-compatible contract**; "both sides edited" → **conflict resolution**. No synonym swaps.
2. **Commit to a target design** when the user asks for "standard" or "better": name the pattern and its parts (for example a bounded tool loop with step limit, schema check and retry), so there is something to accept or reject.
3. **Keep the whole job.** All the user's stages and constraints stay. Add none they did not imply. "Review and fix" stops once, between findings and fixes. If they listed examples, tell the agent to find the ones they missed.
4. **Evidence bar**, one bullet. Audit: `file:line` plus output or a minimal repro, unproven marked `unproven`, no nitpicks. Build: a check that fails before and passes after, what changed tested once, the full suite once at the end.
5. **No "Forbidden" list.** The evidence bar does that job. Keep a "do not" only if the user said it or it protects data.
6. **Visual work:** the agent compares its own screenshot with the user's. Whatever is not marked stays as it is.
7. **For another session:** make it stand alone (repo, branch, issue, files).

## Output

1. The prompt in one fenced block. No preamble.
2. `Attach:` for visual work, if the user gave no image. Omit otherwise.
3. `Terms:` at most 3 lines, `Term — what it enforces here`. Omit if none.
4. `Run this?` and stop. On yes, execute the prompt as written. For another session, leave this line out.
