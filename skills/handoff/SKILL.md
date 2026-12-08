---
name: handoff
description: Checkpoint the current conversation into its run file and open a fresh session in a new herdr tab to continue it.
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

The run file at `~/.claude/runs/<repo>/<run>.md` is the handoff. Write to it only through `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/run-status` (called `run-status` below; always invoke it by that full path).

1. Find the run: `run-status path`. If there is no active run, start one: `run-status start "<short title>" --mode handoff --goal "<what this session was for>"`.
2. Bring it up to date from this conversation. Add only what the file lacks:
   - every rule the user set this session: `run-status rule "…"`
   - every settled decision: `run-status decide "…"`
   - ticket states: `run-status add` / `doing` / `done` / `block ID "reason"`
   - `run-status checkpoint --now "<exact next step, branch, worktree, running services/ports>" --note "<what was tried and why it failed, open questions>"`
   If the user passed arguments, they describe the next session's focus; shape Now around it.
3. Point at artifacts (specs, plans, ADRs, issues, commits, PRs) by path or URL instead of copying them.
4. Never write secrets (tokens, passwords, connection strings) into the file; name the env var instead.
5. Open the next session: `bash ~/.claude/hooks/new-chat-from-handoff.sh "$(${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/run-status path)"`.
6. Reply with the run file path and the new tab's label.
