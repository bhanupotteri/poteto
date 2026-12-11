import json
import os
import re
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
TRIAGE = os.path.join(HERE, "triage")

FAKE_GH = """#!/usr/bin/env python3
import os, sys
d = os.environ["GH_DIR"]
if os.path.exists(os.path.join(d, "fail")):
    sys.stderr.write(open(os.path.join(d, "fail")).read())
    sys.exit(1)
if sys.argv[2] == "list":
    print(open(os.path.join(d, "runs.json")).read())
else:
    print(open(os.path.join(d, sys.argv[3] + ".log")).read())
"""

CLAUDE_MD = """# Rules

Quote every glob, because zsh prints no matches found otherwise.
Never commit ~/.reef: it holds the owner's email, never send it.
"""

NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def dump(obj):
    return json.dumps(obj, separators=(",", ":"))


def use(sid, tid, command, tool="Bash"):
    block = {"type": "tool_use", "id": tid, "name": tool, "input": {"command": command}}
    return dump({"type": "assistant", "sessionId": sid, "timestamp": NOW, "message": {"content": [block]}})


def stop_feedback(sid, uuid, round_no):
    text = (
        'Stop hook feedback:\n["$CLAUDE_PROJECT_DIR"/scripts/check --hook]: '
        f"make check failed (round {round_no} of 3). Fix it before ending the turn:\nmake: *** [lint] Error 1\n"
    )
    return dump({"type": "user", "sessionId": sid, "uuid": uuid, "timestamp": NOW, "hookText": True,
                 "message": {"role": "user", "content": text}})


def fail(sid, tid, content):
    block = {"type": "tool_result", "tool_use_id": tid, "is_error": True, "content": content}
    return dump({"type": "user", "sessionId": sid, "timestamp": NOW, "message": {"content": [block]}})


class Triage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = os.path.realpath(tmp.name)
        self.repo, self.home = os.path.join(root, "repo"), os.path.join(root, "home")
        self.logs, self.gh = os.path.join(root, "logs"), os.path.join(root, "gh")
        bin_dir = os.path.join(root, "bin")
        for d in (self.repo, self.home, self.logs, self.gh, bin_dir):
            os.makedirs(d)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.write(os.path.join(self.repo, "CLAUDE.md"), CLAUDE_MD)
        gh = os.path.join(bin_dir, "gh")
        self.write(gh, FAKE_GH)
        os.chmod(gh, 0o755)
        self.env = {
            **os.environ,
            "HOME": self.home,
            "HARNESS_LOG_DIR": self.logs,
            "GH_DIR": self.gh,
            "PATH": bin_dir + os.pathsep + os.environ["PATH"],
        }
        slug = re.sub(r"[^A-Za-z0-9]", "-", self.repo)
        self.projects = os.path.join(self.home, ".claude", "projects", slug)

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def transcript(self, name, *lines):
        path = os.path.join(self.projects, name)
        self.write(path, "\n".join(lines) + "\n")
        return "~" + path[len(self.home) :]

    def triage(self, *args):
        p = subprocess.run([TRIAGE, *args], cwd=self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def glob_failure(self, sid, prefix):
        return [
            use(sid, "t1", "grep --include=*.go foo ."),
            fail(sid, "t1", f"Exit code 1\n{prefix}: no matches found: --include=*.go"),
        ]

    def test_one_session_is_fixed_in_place(self):
        cite = self.transcript("s1.jsonl", *self.glob_failure("s1", "(eval):1"))
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn(
            "1 session(s) [transcripts] Bash: no matches found: <glob> (1 failures)\n"
            f"  cite: {cite}:2\n"
            "  e.g.: grep --include=*.go foo .\n"
            "  action: fix in place\n",
            out,
        )
        self.assertNotIn("delete:", out)

    def test_two_sessions_get_a_note(self):
        self.transcript("s1.jsonl", *self.glob_failure("s1", "(eval):1"))
        self.transcript("s2.jsonl", *self.glob_failure("s2", "zsh:7"))
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn("2 session(s) [transcripts] Bash: no matches found: <glob> (2 failures)\n", out)
        self.assertIn("  action: add a 1-line note in CLAUDE.md\n", out)
        self.assertNotIn("hint:", out)

    def test_three_sessions_become_a_check(self):
        for sid in ("s1", "s2", "s3"):
            self.transcript(f"{sid}.jsonl", *self.glob_failure(sid, "(eval):1"))
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn("3 session(s) [transcripts] Bash: no matches found: <glob> (3 failures)\n", out)
        self.assertIn("  action: make it a check: PreToolUse hook rejecting it with a fix hint\n", out)
        self.assertIn(
            '  hint: reject calls like "grep --include=*.go foo ." and say: Bash: no matches found: <glob>\n', out
        )
        self.assertIn(
            "  delete: CLAUDE.md:3: Quote every glob, because zsh prints no matches found otherwise.\n", out
        )

    def test_stop_hook_failures_in_three_sessions_become_a_check(self):
        for i, sid in enumerate(("s1", "s2", "s3"), 1):
            lines = (stop_feedback(sid, f"u{i}", i), stop_feedback(sid, f"v{i}", i + 1))
            self.transcript(f"{sid}.jsonl", *lines)
            cite = self.transcript(f"{sid}-fork.jsonl", *lines)
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn(
            "3 session(s) [transcripts] hook:Stop: check --hook]: make check failed (round N of N). "
            "Fix it before ending the turn: (6 failures)\n"
            f"  cite: {cite}:1\n",
            out,
        )
        self.assertIn("  action: already a check: fix what it reports, or scope it to this session's changes\n", out)
        self.assertIn("  hint: it fired in 3 sessions; the cites hold the full feedback\n", out)

    def test_forked_and_subagent_copies_count_once(self):
        lines = self.glob_failure("s1", "(eval):1")
        self.transcript("s1.jsonl", *lines)
        self.transcript("s1-fork.jsonl", *lines)
        self.transcript("s1/subagents/agent-a.jsonl", use("s1", "t9", "ls *.go"), fail("s1", "t9", "no matches found: *.go"))
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn("1 session(s) [transcripts] Bash: no matches found: <glob> (2 failures)\n", out)

    def test_telemetry_sessions_are_not_counted_again_from_transcripts(self):
        error = "Exit code 1\ncat: /tmp/x/missing.txt: No such file or directory"
        row = {"ts": NOW, "session_id": "s1", "event": "PostToolUseFailure", "tool": "Bash", "target": "cat /tmp/x/missing.txt", "exit": 1, "error": error}
        self.write(os.path.join(self.logs, "telemetry.jsonl"), dump(row) + "\n")
        self.transcript("s1.jsonl", use("s1", "t1", "cat /tmp/x/missing.txt"), fail("s1", "t1", error))
        out = self.triage("--no-ci", "--transcripts")
        self.assertIn("1 session(s) [telemetry] Bash: cat: missing.txt: No such file or directory (1 failures)\n", out)

    def test_papercuts_cluster_by_area_and_tried(self):
        rows = [
            {"ts": NOW, "session_id": sid, "skill_or_area": "docs", "tried": f"ran make {n} per the doc", "expected": "a", "got": "no such target", "workaround": "w"}
            for sid, n in (("s1", 1), ("s2", 2))
        ]
        self.write(os.path.join(self.logs, "papercuts.jsonl"), "".join(dump(r) + "\n" for r in rows))
        out = self.triage("--no-ci")
        self.assertIn("2 session(s) [papercuts] papercut: docs: ran make N per the doc (2 failures)\n", out)
        self.assertIn("  e.g.: no such target\n", out)

    def test_secrets_and_reef_are_never_printed(self):
        for sid in ("s1", "s2", "s3"):
            self.transcript(
                f"{sid}.jsonl",
                use(sid, "t1", "curl -H 'X: 1' --data password=hunter2xyz https://h/x"),
                fail(sid, "t1", "denied: owner email never committed, token=sk-abcdefghijklmnop12"),
                use(sid, "t2", "cat /Users/o/.reef/mail.db"),
                fail(sid, "t2", "cat: /Users/o/.reef/mail.db: Permission denied"),
            )
        for args in ((), ("--json",)):
            out = self.triage("--no-ci", "--transcripts", *args)
            for leak in (".reef", "hunter2xyz", "sk-abcdefghijklmnop12"):
                self.assertNotIn(leak, out)
        out = self.triage("--no-ci", "--transcripts")
        self.assertRegex(out, r"\n\d+ lines hidden \(private path\)\n$")
        self.assertIn("token=[redacted]", out)

    def test_gh_failure_skips_ci(self):
        self.write(os.path.join(self.gh, "fail"), "HTTP 404: Not Found (https://api.github.com/x)\n")
        out = self.triage()
        self.assertIn("triage: CI skipped: HTTP 404: Not Found (https://api.github.com/x)\n", out)

    def test_ci_clusters_by_test_name_and_make_target(self):
        runs = [
            {"databaseId": i, "headBranch": f"b{i}", "createdAt": f"2026-12-0{i}T00:00:00Z", "url": f"https://x/runs/{i}"}
            for i in (1, 2, 3)
        ]
        self.write(os.path.join(self.gh, "runs.json"), dump(runs))
        test = "check\tgo\t2026-12-01T00:00:00Z === ^[[31mFAIL^[[0m: e2e TestRoutinesFire/timers.1_a_due (3.17s)\n"
        make = "check\tgo\t2026-12-01T00:00:00Z make[2]: *** [guard] Error 1\ncheck\tgo\t2026-12-01T00:00:01Z make: *** [Makefile:12: gate] Error 2\n"
        self.write(os.path.join(self.gh, "1.log"), test + make)
        self.write(os.path.join(self.gh, "2.log"), test.replace("timers.1_a_due", "timers.2_other") + make)
        self.write(os.path.join(self.gh, "3.log"), make)
        out = self.triage()
        self.assertIn(
            "2 session(s) [ci] CI: TestRoutinesFire (2 failures)\n"
            "  cite: https://x/runs/2\n"
            "  cite: https://x/runs/1\n"
            "  e.g.: b1\n"
            "  e.g.: b2\n"
            "  action: add a 1-line note in CLAUDE.md\n",
            out,
        )
        self.assertIn("1 session(s) [ci] CI: make guard (1 failures)\n  cite: https://x/runs/3\n", out)


if __name__ == "__main__":
    unittest.main()
