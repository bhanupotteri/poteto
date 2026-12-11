import json
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "hook")
VALIDATE = os.path.join(HERE, "validate")

ECHO_HASH = "56a79f3b115448072387c2480044bfa2cf8f90e4f5fddd8c943b4e051b81f80b"
CAT_HASH = "407966cd0f0a9729527c29b94bad64e4e72de83a0c569b802555115a8f8a830c"


def payload(event, **extra):
    return {
        "session_id": "s1",
        "transcript_path": "/x/s1.jsonl",
        "cwd": "/x",
        "hook_event_name": event,
        **extra,
    }


def bash(event, command, **extra):
    return payload(
        event, tool_name="Bash", tool_input={"command": command}, tool_use_id="t1", **extra
    )


def failure(command, error="Exit code 1\ncat: missing-harness-file.txt: No such file or directory"):
    return bash("PostToolUseFailure", command, error=error, is_interrupt=False, duration_ms=9)


class Hook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def run_hook(self, stdin):
        stdin = stdin if isinstance(stdin, str) else json.dumps(stdin)
        env = {**os.environ, "HARNESS_LOG_DIR": self.dir}
        p = subprocess.run([HOOK], input=stdin, capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 0)
        return p.stdout

    def lines(self, name="telemetry.jsonl"):
        path = os.path.join(self.dir, name)
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def line(self):
        (line,) = self.lines()
        self.assertRegex(line.pop("ts"), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
        return line

    def assert_valid(self):
        p = subprocess.run(
            [VALIDATE, "telemetry", os.path.join(self.dir, "telemetry.jsonl")],
            capture_output=True,
            text=True,
        )
        self.assertEqual((p.returncode, p.stdout.split(" ", 2)[0]), (0, "ok"), p.stdout)

    def test_success_line(self):
        out = self.run_hook(bash("PostToolUse", "echo   hi\n", tool_response={}, duration_ms=12))
        self.assertEqual(out, "")
        self.assertEqual(
            self.line(),
            {
                "session_id": "s1",
                "event": "PostToolUse",
                "tool": "Bash",
                "target": "echo hi",
                "target_hash": ECHO_HASH,
                "duration_ms": 12,
                "exit": 0,
                "error": None,
                "retry_count": 0,
                "repeat": False,
            },
        )
        self.assert_valid()

    def test_failure_exit_code_and_error(self):
        self.run_hook(failure("exit 7", error="Exit code 7\n\x1b[31mboom\x1b[0m"))
        self.run_hook(failure("false", error="Command failed"))
        a, b = self.lines()
        self.assertEqual((a["exit"], a["error"]), (7, "Exit code 7\nboom"))
        self.assertEqual((b["exit"], b["error"]), (1, "Command failed"))
        self.assert_valid()

    def test_third_failure_sets_repeat_and_prints_context(self):
        cmd = "cat missing-harness-file.txt"
        outs = [self.run_hook(failure(cmd)) for _ in range(3)]
        self.assertEqual(outs[:2], ["", ""])
        self.assertEqual(
            json.loads(outs[2]),
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUseFailure",
                    "additionalContext": "harness: 3rd try of the same Bash after 2 failures: "
                    "cat missing-harness-file.txt. Step back and change approach, or log a "
                    "papercut.",
                }
            },
        )
        got = [(x["retry_count"], x["repeat"], x["target_hash"]) for x in self.lines()]
        self.assertEqual(got, [(0, False, CAT_HASH), (1, False, CAT_HASH), (2, True, CAT_HASH)])
        self.run_hook(failure("ls nope"))
        self.assertEqual(self.lines()[-1]["retry_count"], 0)
        self.assert_valid()

    def test_success_does_not_count_as_a_retry(self):
        self.run_hook(bash("PostToolUse", "echo hi", tool_response={}))
        self.run_hook(bash("PostToolUse", "echo hi", tool_response={}))
        self.run_hook(bash("PostToolUse", "echo hi", tool_response={}))
        self.assertEqual([x["retry_count"] for x in self.lines()], [0, 0, 0])

    def test_retries_are_per_session(self):
        self.run_hook(failure("ls nope"))
        self.run_hook({**failure("ls nope"), "session_id": "s2"})
        self.assertEqual([x["retry_count"] for x in self.lines()], [0, 0])

    def test_target_per_tool(self):
        self.run_hook(
            payload("PostToolUse", tool_name="Read", tool_input={"file_path": "/x/a.go"})
        )
        self.run_hook(
            payload("PostToolUse", tool_name="Grep", tool_input={"pattern": "a", "path": "/x"})
        )
        read, grep = self.lines()
        self.assertEqual(read["target"], "/x/a.go")
        self.assertEqual(grep["target"], '{"path":"/x","pattern":"a"}')

    def test_interrupt_and_stop(self):
        self.run_hook(payload("Interrupt", source="user", reason="stop", via="terminal"))
        self.run_hook(payload("Stop", stop_hook_active=False, last_assistant_message="done"))
        interrupt, stop = self.lines()
        for line in (interrupt, stop):
            line.pop("ts")
        self.assertEqual(
            interrupt,
            {
                "session_id": "s1",
                "event": "Interrupt",
                "tool": "Interrupt",
                "target": None,
                "target_hash": None,
                "duration_ms": None,
                "exit": None,
                "error": "stop",
                "retry_count": 0,
                "repeat": False,
            },
        )
        self.assertEqual(
            (stop["event"], stop["tool"], stop["target"], stop["error"]),
            ("Stop", "Stop", None, None),
        )
        self.assert_valid()

    def test_secrets_are_redacted(self):
        cmd = (
            'curl -H "Authorization: Bearer abc123def456" https://bob:hunter2@example.com/x '
            "--password=hunter2 API_KEY=abc sk-ant-api03-abcdefghijklmnop "
            "ghp_abcdefghijklmnopqrstuvwxyz0123 github_pat_abcdefghijklmnopqrstuv "
            "AKIAABCDEFGHIJKLMNOP"
        )
        pem = "-----BEGIN RSA PRIVATE KEY-----\nMIIEabc\n-----END RSA PRIVATE KEY-----"
        self.run_hook(failure(cmd, error=f"Exit code 1\ntoken=zzz\n{pem}\nafter"))
        line = self.line()
        self.assertEqual(
            line["target"],
            'curl -H "Authorization: Bearer [redacted]" https://[redacted]@example.com/x '
            "--password=[redacted] API_KEY=[redacted] [redacted] [redacted] [redacted] "
            "[redacted]",
        )
        self.assertEqual(line["error"], "Exit code 1\ntoken=[redacted]\n[redacted]\nafter")
        self.assert_valid()

    def test_truncation(self):
        self.run_hook(failure("echo " + "a" * 500, error="Exit code 1\n" + "b" * 6000))
        line = self.line()
        self.assertEqual(line["target"], "echo " + "a" * 195)
        self.assertEqual(line["error"], "Exit code 1\n" + "b" * (2048 - 12))
        self.assert_valid()

    def test_reef_values_are_dropped(self):
        self.run_hook(failure("cat ~/.reef/memory.md", error="Exit code 1\nno /.reef/x.md here"))
        line = self.line()
        self.assertEqual((line["target"], line["error"]), ("[reef]", "[reef]"))
        self.assertRegex(line["target_hash"], r"^[0-9a-f]{64}$")
        self.assert_valid()

    def test_reef_dir_without_trailing_slash_is_dropped(self):
        self.run_hook(failure("cd /Users/x/.reef && cat memory.md"))
        self.assertEqual(self.line()["target"], "[reef]")

    def test_crash_exits_zero_and_logs(self):
        out = self.run_hook("not json")
        self.assertEqual(out, "")
        self.assertEqual(self.lines(), [])
        (err,) = self.lines("harness-errors.jsonl")
        self.assertRegex(err.pop("ts"), r"^\d{4}-\d\d-\d\dT")
        self.assertEqual(
            err,
            {
                "event": None,
                "error": "json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)",
            },
        )

    def test_crash_names_the_event(self):
        self.run_hook(payload("PostToolUse"))
        (err,) = self.lines("harness-errors.jsonl")
        self.assertEqual((err["event"], err["error"]), ("PostToolUse", "KeyError: 'tool_name'"))

    def test_unwritable_log_dir_still_exits_zero(self):
        blocker = os.path.join(self.dir, "file")
        open(blocker, "w").close()
        env = {**os.environ, "HARNESS_LOG_DIR": os.path.join(blocker, "sub")}
        p = subprocess.run([HOOK], input="{", capture_output=True, text=True, env=env)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


class LogDir(unittest.TestCase):
    def test_worktrees_share_the_main_checkouts_log_dir(self):
        with tempfile.TemporaryDirectory() as home:
            repo = os.path.join(home, "my-repo")
            wt = os.path.join(home, "wt")
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
            subprocess.run(["git", "init", "-q", repo], check=True)
            subprocess.run(
                [*git, "-C", repo, "commit", "-q", "--allow-empty", "-m", "x"], check=True
            )
            subprocess.run([*git, "-C", repo, "worktree", "add", "-q", wt], check=True)
            env = {k: v for k, v in os.environ.items() if k != "HARNESS_LOG_DIR"}
            env["HOME"] = home
            stdin = json.dumps(payload("Stop", cwd=wt))
            p = subprocess.run([HOOK], input=stdin, capture_output=True, text=True, env=env)
            self.assertEqual(p.returncode, 0)
            self.assertTrue(
                os.path.exists(os.path.join(home, ".claude/friction/my-repo/telemetry.jsonl"))
            )


if __name__ == "__main__":
    unittest.main()
