#!/usr/bin/env python3
"""Claude Code guard hooks, shared by ~/.claude and ~/.claude-secondary.

PreToolUse(Bash):
  ask  - remote DB writes ($DEV/$QA/$PROD/$STUDIO), cluster/cloud writes outside
         the jelly-fish context, pushes to shared branches, force pushes, PR merges
  deny - AI attribution in commits/PRs; internal plan ids in commit messages
  deny - in an isolated agent worktree, command shapes the worktree guard can't verify
PreToolUse(Agent):
  deny - in a poteto-mode session, a generic agent (general-purpose/claude/fork)
         whose prompt isn't read-only: code goes to poteto-agent
UserPromptSubmit:
  warn - pasted secrets
"""
import json
import os
import re
import shlex
import subprocess
import sys

REMOTE_DB = re.compile(r"\$\{?(DEV|QA|QA_STAGE|PROD|STUDIO)\b")
SQL_WRITE = re.compile(
    r"\b(insert\s+into|update\s+[\w.\"]+\s+set|delete\s+from|drop\s+\w|alter\s+\w|truncate\b"
    r"|create\s+(or\s+replace\s+|unique\s+)?(table|index|view|schema|function|trigger|type|extension|role|user|database|sequence|materialized)"
    r"|grant\b|revoke\b|copy\s+[\w.\"]+\s+from|vacuum\b|reindex\b|refresh\s+materialized|comment\s+on|call\s+\w)",
    re.I,
)
GOOSE_WRITE = re.compile(r"\bgoose\b.*\b(up|up-by-one|up-to|down|down-to|redo|reset|fix)\b")
KUBECTL_WRITE = {
    "apply", "create", "delete", "patch", "edit", "replace", "scale", "annotate", "label",
    "taint", "cordon", "uncordon", "drain", "set", "expose", "run", "autoscale", "cp",
}
ROLLOUT_WRITE = {"restart", "undo", "pause", "resume"}
AZ_WRITE = {
    "create", "delete", "update", "set", "start", "stop", "restart", "deploy", "run", "purge",
    "import", "assign", "remove", "add", "reset", "invoke", "queue", "cancel", "approve",
    "swap", "scale", "upgrade",
}
AZ_SAFE = (("account", "set"), ("login",), ("logout",), ("config", "set"))
FLAGS_WITH_VALUE = {
    "-n", "--namespace", "--context", "-o", "--output", "-l", "--selector", "-c",
    "--container", "--kubeconfig", "--kube-context", "-f", "--filename",
}
SHARED_BRANCH = re.compile(r"^(dev|develop|main|master|qa|staging|prod|production|release.*)$")
ATTRIBUTION = re.compile(
    r"co-authored-by:\s*claude|generated with \[?claude|claude-session:|noreply@anthropic\.com|🤖", re.I
)
INTERNAL_ID = re.compile(
    r"\b([BGQ]\d{1,2}(\.\d+)?|gap[-\s]?\d+|slice[-\s]?\d+|ticket[-\s]?#?\d+|(plane|lane)\s+[A-Z])\b"
)
SECRETS = [
    ("bearer token", re.compile(r"bearer\s+eyJ[\w-]{10,}\.[\w-]{10,}", re.I)),
    ("JWT", re.compile(r"\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}")),
    ("DB URL with password", re.compile(r"\b(postgres(ql)?|mysql|mongodb(\+srv)?|redis)://[^:\s/]+:[^@\s]+@")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("API key", re.compile(r"\b(sk-ant-[\w-]{20,}|sk-[A-Za-z0-9]{32,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|xox[abpr]-[\w-]{10,})")),
    ("password", re.compile(r"\b(password|passwd|pwd)\s*[=:]\s*\S{6,}", re.I)),
]


def segments(cmd):
    return [s for s in re.split(r"&&|\|\||;|\||\n", cmd) if s.strip()]


def words(seg):
    try:
        return shlex.split(seg)
    except ValueError:
        return seg.split()


def read(path, cwd):
    try:
        with open(os.path.join(cwd, os.path.expanduser(path)), errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def flag_values(ws, names):
    out = []
    for i, w in enumerate(ws):
        if w in names and i + 1 < len(ws):
            out.append(ws[i + 1])
        for n in names:
            if n.startswith("--") and w.startswith(n + "="):
                out.append(w.split("=", 1)[1])
    return out


def positional(ws):
    out, skip = [], False
    for w in ws:
        if skip:
            skip = False
        elif w.startswith("-"):
            skip = w in FLAGS_WITH_VALUE
        else:
            out.append(w)
    return out


def remote_db_write(cmd, cwd):
    if not REMOTE_DB.search(cmd):
        return None
    if GOOSE_WRITE.search(cmd):
        return "goose migration against a remote DB"
    if SQL_WRITE.search(cmd):
        return "SQL write against a remote DB"
    for f in flag_values(words(cmd), ("-f", "--file")):
        if SQL_WRITE.search(read(f, cwd)):
            return f"SQL write in {f} against a remote DB"
    return None


def kube_context(ws):
    ctx = flag_values(ws, ("--context", "--kube-context"))
    if ctx:
        return ctx[0]
    try:
        return subprocess.run(["kubectl", "config", "current-context"],
                              capture_output=True, text=True, timeout=3).stdout.strip()
    except Exception:
        return ""


def cluster_write(seg):
    ws = words(seg)
    for i, w in enumerate(ws):
        tool, args = os.path.basename(w), positional(ws[i + 1:])
        if tool == "kubectl" and args:
            verb = args[0]
            if verb in KUBECTL_WRITE or (verb == "rollout" and len(args) > 1 and args[1] in ROLLOUT_WRITE):
                ctx = kube_context(ws)
                if ctx != "jelly-fish":
                    return f"kubectl {verb} on context '{ctx or 'unknown'}'"
        elif tool == "helm" and args and args[0] in ("install", "upgrade", "uninstall", "delete", "rollback"):
            if kube_context(ws) != "jelly-fish":
                return f"helm {args[0]} outside jelly-fish"
        elif tool == "argocd" and len(args) > 1 and args[0] == "app" and args[1] in (
                "sync", "delete", "set", "rollback", "terminate-op", "patch"):
            return f"argocd app {args[1]}"
        elif tool == "az" and args:
            if any(tuple(args[:len(p)]) == p for p in AZ_SAFE):
                return None
            hit = next((a for a in args if a in AZ_WRITE), None)
            if hit:
                return f"az {' '.join(args[:args.index(hit) + 1])}"
    return None


def git_args(ws):
    for i, w in enumerate(ws):
        if os.path.basename(w) == "git":
            j, d = i + 1, None
            while j < len(ws) and ws[j].startswith("-"):
                if ws[j] == "-C" and j + 1 < len(ws):
                    d, j = ws[j + 1], j + 1
                j += 1
            return d, ws[j:]
    return None, []


def current_branch(d):
    try:
        return subprocess.run(["git", "-C", d, "symbolic-ref", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=3).stdout.strip()
    except Exception:
        return ""


def risky_push(seg, cwd):
    d, args = git_args(words(seg))
    if not args or args[0] != "push":
        return None
    flags = [a for a in args[1:] if a.startswith("-")]
    refs = [a for a in args[1:] if not a.startswith("-")][1:]  # first positional is the remote
    if any(f in ("-f", "-d", "--delete", "--mirror") or f.startswith("--force") for f in flags):
        return "force/delete push"
    if any(r.startswith((":", "+")) for r in refs):
        return "force/delete push"
    targets = [r.split(":")[-1].removeprefix("refs/heads/") for r in refs]
    if not targets or targets == ["HEAD"]:
        targets = [current_branch(os.path.join(cwd, d) if d else cwd)]
    shared = next((t for t in targets if SHARED_BRANCH.match(t)), None)
    return f"push to shared branch '{shared}'" if shared else None


def is_commit(cmd):
    return bool(re.search(r"\bgit\b[^|;&\n]*\bcommit\b", cmd))


def publishes_text(cmd):
    return is_commit(cmd) or bool(re.search(
        r"\bgit\b[^|;&\n]*\btag\b|\bgh\s+(pr|issue)\s+(create|edit|comment|merge|close)|\bgh\s+release\s+create", cmd))


def commit_message(cmd, cwd):
    ws = words(cmd)
    parts = flag_values(ws, ("-m", "--message"))
    parts += [read(f, cwd) for f in flag_values(ws, ("-F", "--file"))]
    parts += [body for _, body in re.findall(r"<<-?\s*'?(\w+)'?\n(.*?)\n\1", cmd, re.S)]
    return "\n".join(parts)


def emit(event, **kw):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, **kw}}))
    sys.exit(0)


POTETO_SESSION = re.compile(r"<command-name>/(poteto:)?(poteto-mode|grill|improve)</command-name>")
GENERIC_AGENTS = {"", "general-purpose", "claude", "fork"}


def poteto_agent_only(data):
    ti = data.get("tool_input") or {}
    if ti.get("subagent_type", "") not in GENERIC_AGENTS or "read-only" in ti.get("prompt", "").lower():
        return
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true" and not POTETO_SESSION.search(read(data.get("transcript_path") or "", "/")):
        return
    emit("PreToolUse", permissionDecision="deny", permissionDecisionReason=(
        "Blocked: poteto-mode session. Code goes to subagent_type \"poteto:poteto-agent\"; searches to \"Explore\". "
        "A generic agent is allowed only when its prompt says it is read-only."))


WORKTREE_AGENT = re.compile(r"/\.claude/worktrees/agent-")
UNVERIFIABLE = [
    ("cd to an absolute path", re.compile(r"(^|[;&|]\s*)cd\s+[~/]")),
    ("echo $?", re.compile(r"echo\s+\$\?")),
    ("a heredoc script", re.compile(r"\b(python3?|bash|sh|zsh|node|ruby|perl)\b[^\n]*<<")),
    ("eval", re.compile(r"(^|[;&|(]\s*)eval\b")),
]


def worktree_agent_shape(cmd, cwd):
    if not WORKTREE_AGENT.search(cwd):
        return
    hit = next((name for name, rx in UNVERIFIABLE if rx.search(cmd)), None)
    if hit:
        emit("PreToolUse", permissionDecision="deny", permissionDecisionReason=(
            f"Blocked: {hit} in an agent worktree; the worktree guard can't verify it. "
            "Run one plain command from your cwd; write scripts to a file first."))


def pre_tool_use(data):
    if data.get("tool_name") in ("Agent", "Task"):
        return poteto_agent_only(data)
    if data.get("tool_name") != "Bash":
        return
    cmd = (data.get("tool_input") or {}).get("command", "")
    cwd = data.get("cwd") or os.getcwd()
    worktree_agent_shape(cmd, cwd)

    if publishes_text(cmd):
        text = cmd + "\n" + "\n".join(read(f, cwd) for f in flag_values(words(cmd), ("-F", "--file", "--body-file")))
        if ATTRIBUTION.search(text):
            emit("PreToolUse", permissionDecision="deny", permissionDecisionReason=(
                "Blocked: AI attribution (Co-Authored-By Claude, 'Generated with Claude', Claude-Session, 🤖) "
                "is never allowed in commits, PRs or issues. Remove it and retry."))
        if is_commit(cmd):
            hit = INTERNAL_ID.search(commit_message(cmd, cwd))
            if hit:
                emit("PreToolUse", permissionDecision="deny", permissionDecisionReason=(
                    f"Blocked: internal plan id '{hit.group(0)}' in a commit message. "
                    "Describe the change instead of naming plan/gap/ticket labels, then retry."))

    reasons = [r for r in [remote_db_write(cmd, cwd)] if r]
    for seg in segments(cmd):
        for r in (cluster_write(seg), risky_push(seg, cwd)):
            if r and r not in reasons:
                reasons.append(r)
    if re.search(r"\bgh\s+pr\s+merge\b", cmd):
        reasons.append("gh pr merge")
    if reasons:
        emit("PreToolUse", permissionDecision="ask",
             permissionDecisionReason="Guard: " + "; ".join(reasons) + ". Needs your explicit approval.")


def user_prompt_submit(data):
    prompt = data.get("prompt", "")
    found = [name for name, rx in SECRETS if rx.search(prompt)]
    if found:
        print(json.dumps({
            "systemMessage": f"⚠ Prompt looks like it contains a secret ({', '.join(found)}). "
                             "It is now in the transcript; rotate it if it matters.",
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": f"The user's prompt contains a secret ({', '.join(found)}). Use it only "
                "for the command at hand. Never write it into files, commits, handoffs, memory or skills, "
                "and never echo it back; reference it via an env var instead.",
            },
        }))


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    {"PreToolUse": pre_tool_use, "UserPromptSubmit": user_prompt_submit}.get(
        data.get("hook_event_name"), lambda _: None)(data)
