---
name: improve
description: Scan code for layers, wrappers and dead code to remove, show an HTML report, then refactor the picks with proof nothing changed. Shortcut for poteto-mode's improve playbook. Usage /improve [auto|guided] [folder].
argument-hint: "[auto|guided] [folder]"
disable-model-invocation: true
---

Run poteto-mode's improve playbook.

1. Arguments: an optional mode (`auto` or `guided`, default `guided`), then an optional folder (default: the whole repo).
2. Read `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/SKILL.md` (house rules) and `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/playbooks/improve.md`.
3. Start the run: `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/run-status start "improve <folder or repo>" --mode <mode> --goal "improve: <scope>; done = picked findings refactored and proven unchanged"`.
4. Follow the playbook's steps exactly.
