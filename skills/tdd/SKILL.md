---
name: tdd
description: "Fix a bug test-first with one failing regression test. Use only when the user asks for TDD, a failing test or a regression test, or the bug has an obvious cheap local test target. Skip when the test path is unclear, slow or integration-heavy."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/tdd/SKILL.md; adapted for Claude Code -->

# TDD bug fix

Make the bug fail in one test before changing production code, then make it pass.

The user wants few unit tests. Write one behaviour-level test through what a caller uses (an HTTP handler, a CLI command, an exported function), not one per internal helper. Add a case to an existing test before creating a new file. If a test would need broad harness setup, heavy mocks, slow end-to-end infrastructure, production-only state, vague repro steps or fixture churn, skip it and use the closest useful check.

## Steps

1. Pin down intended behaviour, current behaviour, the code path and the smallest repro.
2. Use the existing test closest to that path, at the highest level that is still fast and deterministic. If no practical path is obvious, don't build one.
3. Write the smallest test that would have caught the bug. Assert intended behaviour, not the current implementation.
4. Run it before fixing (`go test ./internal/x -run TestName`). Confirm it fails for the intended reason; if not, fix the test first.
5. Make the smallest production change that keeps nearby contracts.
6. Rerun the test, then the repo's usual checks.

## No practical test

Use a script in `/tmp`, a curl or CLI repro, browser automation, or a log assertion. No test beats a bad test: one that mostly tests mocks, pins implementation details, depends on timing or global state, needs costly infrastructure, or would be deleted after the fix.

## Guardrails

- Don't change tests to match a wrong implementation.
- Don't weaken assertions unless expected behaviour really changed, and say why.
- No fixture churn or extra coverage.
- For a flaky bug, make the test deterministic where possible and say what it locks down.
- If the bug reveals a wider class of failures, name the class in the report. Add sibling tests only if the user asks.

## Report

The failing-before test and its failure, the passing-after run and other checks. If you couldn't show failing-before, say why and what check you used instead.
