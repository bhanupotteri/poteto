---
name: audit
description: Audit this repo for friction that repeats across Claude Code sessions. Use when the owner says "audit this repo", "what keeps going wrong here" or similar. Reads logs, CI and past transcripts; files nothing.
---

# Audit

1. From the repo root, run `"${CLAUDE_PLUGIN_ROOT}/harness/triage" --transcripts`. It reads local logs, CI and past transcripts and writes nothing.
2. Present the clusters with 3 or more sessions first, in plain words: what failed, in how many sessions, the proposed check, and the prose lines it would let the owner delete. Then the 2-session clusters in one line each. Skip the rest unless asked.
3. Ask which to act on. Act only on those.

Never file issues. Never schedule this. If triage prints a `skipped` or `none at` line, say so and go on.
