---
name: grill
description: Grill the user about a plan or design until it can be cut into tickets. Shortcut for poteto-mode's grill playbook. Usage: /poteto:grill followed by the topic.
argument-hint: "<topic>"
disable-model-invocation: true
---

Run poteto-mode's grill playbook on the topic in the arguments, in guided mode.

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/SKILL.md` (house rules) and `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/playbooks/grill.md`.
2. Start the run: `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/run-status start "<topic>" --mode guided --goal "grill then build: <topic>"`.
3. Follow the playbook's steps exactly.
