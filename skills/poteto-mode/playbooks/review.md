# Review

**You own the verdict.** Scope: the diff since a fixed point (branch base, commit, "since X"), or the working tree (`git add -N .` first so new files show).

1. Find the spec: the ticket/issue, the run file Goal, or ask. Find the standards: docs/style.md, AGENTS.md, CLAUDE.md.
2. `$S/preflight --base <base>` for the numbers.
3. Run in parallel, in the background: `interrogate` (Standards + Spec axes, opus + sonnet reviewers) and the `comment-sicko` agent on the same scope.
4. Merge the findings yourself. Drop noise with a one-line reason. Rank the rest: defect, spec gap, standards, simplification. Each with `file:line` and the concrete fix.
5. Simplify pass: for every new layer, wrapper, option or guard in the diff, ask "does the task need this now?" If not, it's a finding.
6. auto: fix defects and spec gaps with a fresh `poteto-agent`, rerun the gate and preflight. guided: list them and wait.

**Reply:** verdict (ship / fix first), ranked findings, preflight numbers before → after, what you fixed.
