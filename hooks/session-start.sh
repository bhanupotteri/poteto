#!/bin/sh
# Cloud sessions only: the plugin is disabled locally, but this keeps a local load harmless too.
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
skill="$CLAUDE_PLUGIN_ROOT/skills/poteto-mode/SKILL.md"
python3 - "$skill" <<'EOF'
import json, sys
skill = sys.argv[1]
ctx = (
    "This cloud session runs in poteto mode. Every task the user gives is a poteto-mode task, "
    "even when they don't type the command. Before your first action on each task, read "
    f"{skill} in full (the `${{CLAUDE_PLUGIN_ROOT}}` in it is {skill.rsplit('/skills/', 1)[0]}) and follow it "
    "exactly as if the user had run /poteto:poteto-mode auto with their message as the goal: "
    "pick the playbook, apply the house rules, use the poteto:poteto-agent subagent for code, "
    "and end with its closing report. Use guided mode only when the user asks for it."
)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
EOF
