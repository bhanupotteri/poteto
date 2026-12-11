---
name: log-papercut
description: Invoke this on your own, without being asked, whenever a stale doc, a wrong or broken flag or command, or a README, playbook, skill or CLAUDE.md instruction that does not match reality forces you to work around it. Also invoke it when a tool result says "harness: 3rd try". Log it, then carry on with the task.
allowed-tools: Bash(${CLAUDE_PLUGIN_ROOT}/harness/papercut:*)
---

# Log a papercut

Run once per mismatch:

```
"${CLAUDE_PLUGIN_ROOT}/harness/papercut" --area="<skill, doc or tool>" --tried="<what the instruction said to do>" --expected="<what it promised>" --got="<what happened, error text>" --workaround="<what you did instead>"
```

Example: `--area="SETUP.md env vars" --tried="set LEGACY_DB_URL as SETUP.md says" --expected="the app reads it" --got="ignored; config.py reads DATABASE_URL" --workaround="set DATABASE_URL instead"`

Fields are short facts, one line each. No secrets. It prints `logged papercut` and never fails.

Log it, then continue the task. Never stop or ask.
