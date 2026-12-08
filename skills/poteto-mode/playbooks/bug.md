# Bug

**You own the fix. Every shipped line traces to evidence.** (pstack Bug fix, Fix Root Causes)

1. Reproduce it yourself. Local: run it. jelly-fish: on the `jelly-fish` cluster. Remote envs: read-only (`kubectl --context <ctx> logs|describe`, CI run logs; a work kit may name more); never change remote state to reproduce. Ask the user only for what you truly can't reach (their phone, prod DB), and say exactly what to run.
2. List the candidate causes. `how` over the area, `why` for regressions (what changed and when). Rule them out one at a time with real evidence: logs, a query, a print, a failing test. Don't guess. If two fixes in a row fail, question the shared assumption behind them.
3. Plan the smallest fix at the root cause. If it crosses a module boundary, `architect` first.
4. If there's a cheap local test path, `tdd`: the failing test first, then the fix. Skip for expensive or integration-only paths and say why.
5. auto: delegate the fix to `poteto-agent` with the root cause, files and the repro. guided: fix it in the main session, uncommitted.
6. Verify on the same surface as step 1: the original repro now passes. Paste before/after output. Unit tests alone don't prove the bug is gone.
7. `blast-radius` if the fix touches shared code. Then `ship.md` when the user says.

**Reply:** what was broken, root cause (with the evidence), the fix, before/after proof.
