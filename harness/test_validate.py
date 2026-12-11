import json
import os
import subprocess
import tempfile
import unittest

VALIDATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate")

TELEMETRY = {
    "ts": "2026-12-10T22:05:00.123Z",
    "session_id": "s1",
    "event": "PostToolUse",
    "tool": "Bash",
    "target": "echo hi",
    "target_hash": "a" * 64,
    "duration_ms": 12,
    "exit": 0,
    "error": None,
    "retry_count": 0,
    "repeat": False,
}

PAPERCUT = {
    "ts": "2026-12-10T22:05:00+05:30",
    "session_id": "s1",
    "skill_or_area": "docs",
    "tried": "make check",
    "expected": "pass",
    "got": "failed on another session's work",
    "workaround": "ran it in the worktree",
}


def run(kind, *lines):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "f.jsonl")
        with open(path, "w") as f:
            for line in lines:
                f.write((line if isinstance(line, str) else json.dumps(line)) + "\n")
        p = subprocess.run([VALIDATE, kind, path], capture_output=True, text=True)
        return p.returncode, p.stdout.replace(path, "f.jsonl")


class Validate(unittest.TestCase):
    def test_good_lines_pass(self):
        nulls = {**TELEMETRY, "target": None, "target_hash": None, "duration_ms": None, "exit": None}
        self.assertEqual(run("telemetry", TELEMETRY, nulls), (0, "ok 2 lines\n"))
        self.assertEqual(run("papercuts", PAPERCUT), (0, "ok 1 lines\n"))

    def test_missing_field(self):
        line = {k: v for k, v in TELEMETRY.items() if k != "tool"}
        self.assertEqual(run("telemetry", line), (1, "f.jsonl:1: tool: missing required field\n"))

    def test_unexpected_field(self):
        self.assertEqual(
            run("papercuts", {**PAPERCUT, "extra": 1}), (1, "f.jsonl:1: extra: unexpected field\n")
        )

    def test_wrong_type(self):
        self.assertEqual(
            run("telemetry", {**TELEMETRY, "duration_ms": "12"}),
            (1, "f.jsonl:1: duration_ms: expected integer or null, got string\n"),
        )
        self.assertEqual(
            run("telemetry", {**TELEMETRY, "repeat": 1}),
            (1, "f.jsonl:1: repeat: expected boolean, got integer\n"),
        )

    def test_not_in_enum(self):
        self.assertEqual(
            run("telemetry", {**TELEMETRY, "event": "Start"}),
            (
                1,
                "f.jsonl:1: event: must be one of PostToolUse, PostToolUseFailure, Interrupt, Stop\n",
            ),
        )

    def test_below_minimum(self):
        self.assertEqual(
            run("telemetry", {**TELEMETRY, "retry_count": -1}),
            (1, "f.jsonl:1: retry_count: must be >= 0\n"),
        )

    def test_pattern_mismatch(self):
        self.assertEqual(
            run("telemetry", {**TELEMETRY, "target_hash": "abc"}),
            (1, "f.jsonl:1: target_hash: does not match ^[0-9a-f]{64}$\n"),
        )
        self.assertEqual(
            run("papercuts", {**PAPERCUT, "got": ""}), (1, "f.jsonl:1: got: does not match \\S\n")
        )

    def test_bad_json_and_line_numbers(self):
        self.assertEqual(
            run("papercuts", PAPERCUT, "{nope", "[1]"),
            (
                1,
                "f.jsonl:2: (line): not valid JSON\nf.jsonl:3: (line): expected object, got array\n",
            ),
        )

    def test_unknown_kind(self):
        self.assertEqual(run("other", PAPERCUT)[0], 2)


if __name__ == "__main__":
    unittest.main()
