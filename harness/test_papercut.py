import json
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PAPERCUT = os.path.join(HERE, "papercut")
VALIDATE = os.path.join(HERE, "validate")

ARGS = {
    "area": "build",
    "tried": "./build --fast",
    "expected": "a build",
    "got": "unknown flag --fast",
    "workaround": "used --quick",
}


class Papercut(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def run_papercut(self, session="s1", **overrides):
        args = {**ARGS, **overrides}
        argv = [PAPERCUT]
        for name, value in args.items():
            if value is not None:
                argv.append(f"--{name}={value}")
        env = {**os.environ, "HARNESS_LOG_DIR": self.dir, "CLAUDE_CODE_SESSION_ID": session}
        if session is None:
            del env["CLAUDE_CODE_SESSION_ID"]
        return subprocess.run(argv, capture_output=True, text=True, env=env)

    def lines(self):
        path = os.path.join(self.dir, "papercuts.jsonl")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def test_valid_line_written(self):
        p = self.run_papercut()
        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "logged papercut\n", ""))
        (line,) = self.lines()
        self.assertRegex(line.pop("ts"), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
        self.assertEqual(
            line,
            {
                "session_id": "s1",
                "skill_or_area": "build",
                "tried": "./build --fast",
                "expected": "a build",
                "got": "unknown flag --fast",
                "workaround": "used --quick",
            },
        )
        v = subprocess.run(
            [VALIDATE, "papercuts", os.path.join(self.dir, "papercuts.jsonl")],
            capture_output=True,
            text=True,
        )
        self.assertEqual((v.returncode, v.stdout), (0, "ok 1 lines\n"))

    def test_value_starting_with_dash(self):
        self.run_papercut(got="--fast")
        self.assertEqual(self.lines()[0]["got"], "--fast")

    def test_unknown_session(self):
        self.run_papercut(session=None)
        self.assertEqual(self.lines()[0]["session_id"], "unknown")

    def test_redacts_and_caps(self):
        self.run_papercut(got="token=abc123def used", tried="x" * 600)
        (line,) = self.lines()
        self.assertEqual(line["got"], "token=[redacted] used")
        self.assertEqual(line["tried"], "x" * 500)

    def test_reef_path_is_dropped(self):
        self.run_papercut(workaround="cat ~/.reef/memory.md")
        self.assertEqual(self.lines()[0]["workaround"], "[reef]")

    def test_missing_argument_exits_zero_and_writes_nothing(self):
        p = self.run_papercut(workaround=None)
        self.assertEqual((p.returncode, p.stdout), (0, ""))
        self.assertEqual(p.stderr, "papercut not logged: the following arguments are required: --workaround\n")
        self.assertEqual(self.lines(), [])

    def test_empty_argument_exits_zero_and_writes_nothing(self):
        p = self.run_papercut(got="  ")
        self.assertEqual((p.returncode, p.stderr), (0, "papercut not logged: --got is empty\n"))
        self.assertEqual(self.lines(), [])


if __name__ == "__main__":
    unittest.main()
