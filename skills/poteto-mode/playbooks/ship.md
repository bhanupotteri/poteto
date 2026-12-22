# Ship

**Hooks ask before any shared-branch push or merge; that prompt is the user's approval.**

1. One outside look, if none has happened on this diff: `review.md` when it is over 200 changed lines or touches a migration, auth or tenant scoping; otherwise the `fresh-eyes` skill. For a PR, draft the body first and include it. Fix what matters.
   Then the gate, on the final code: `$S/preflight --check "<repo gate>"` (jelly-fish: `make lint test` with TEST_DATABASE_URL). Fix failures first. If you ran this gate on this exact commit with a clean tree and it passed, quote that result and drop `--check`.
2. By repo:
   - **jelly-fish with a gh issue** → follow `<repo>/.claude/skills/close-issue/SKILL.md` step by step (user-invoked only, so read it): proves criteria, redeploys, stops for "go", pushes main, closes the issue. If the request itself said "push", that is the go; the hook's push prompt is the final check.
   - **jelly-fish without an issue** → commit, show the diff summary, push to main only after the user says go.
   - **Other repos** → the `ship` skill (or the repo's work kit): feature branch, PR, no push to the target branch.
3. Commit messages: conventional prefix, one line, no internal ids, no attribution. Run `unslop` on the PR body.
4. After the push or when the user says "merged": watch the deploy in the background (GitHub: `gh run watch`; a work kit may give its own watcher). Report when it exits.
5. `$S/run-status finish` when the run's Goal is met.

**Reply:** closing report with the PR or commit link and the watch result.
