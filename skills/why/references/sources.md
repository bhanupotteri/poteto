# Source playbooks

Give each investigator only its own section. Repos: jelly-fish is on GitHub (`gh`). For other repos, a work kit skill names its sources. Everything here is read-only.

## Source control

Holds commits, PR bodies and review threads, code comments, TODOs, tests, CHANGELOG. The most trustworthy source, tied directly to the code.

```bash
git log --follow --oneline -- <file>          # history through renames
git log -S '<exact string>' -- <file>          # commits that added or removed this text
git log -G '<regex>' -- <file>
git blame -L <start>,<end> <file>
git show <hash>
rg -n -C2 '(TODO|FIXME|HACK|XXX|NOTE)' <file>
rg -l '<symbol>' --glob '*_test.go'            # test names often encode the edge case
```

PRs:

```bash
gh pr view <n> --json title,body,author,mergedAt,closingIssuesReferences,comments,reviews,files
gh pr list --state merged --search '<term>'
```

Good evidence: a PR body that states the problem, a review thread debating options, a comment explaining a constraint, a test like `TestRejectsEmptyTitle`, a commit naming an issue or incident.

Pitfalls: squash merges hide branch commits, so read the PR. Commit messages like "small refactor" can hide behavior changes; read the diff. A pattern may be copied; find where it first appeared and investigate that commit. Skip bot commits (dependabot, renovate). The code itself is not evidence of intent.

## Written decisions

- Repo: `docs/adr/`, `docs/design/`, other `docs/*.md`, per-module `CLAUDE.md` / `AGENTS.md`. Grep for the symbol, file name, feature name, and the literal value.
- Run files: `~/.claude/runs/<repo>/*.md` and `~/.claude/runs/<repo>/archive/*.md`. Read the `## Decisions` section, and `## Notes` / `## Log` around the same date. Match on dates from `git log` as well as keywords.

ADRs and run-file decisions are Direct evidence when they name the choice. Note the date and check it against the commit dates: a decision written after the code may be a rationalization.

## Notes and tracker

- Obsidian vault: `~/obsidian/vault`. Grep it (`rg -n -i '<term>' ~/obsidian/vault`). Agent-written synthesis pages are leads: find the primary source they cite.
- jelly-fish: `gh issue list --state all --search '<term>'`, `gh issue view <n> --comments`.

Good evidence: an issue or note stating the user need or outside constraint before the code landed.

## CI and runtime

- jelly-fish: `gh run list --workflow <name>`, `gh run view <id> --log-failed`.
- Cluster, read-only: `kubectl --context <ctx> get events`, `kubectl --context <ctx> logs`. jelly-fish is context `jelly-fish`; always pass `--context`.

Look for failures, flaky runs or errors whose timing matches the commit that added the target. Current logs only show today's behavior; say so when that limits the finding.

## Data

For "where did this number come from" questions. Read-only only.

- jelly-fish: `psql "$(zsh -ic jellyfish_db)" -c "select …"` (needs `make db` forwarding :5433). SELECT only. Never print or save the URL.

Report the tables, time window, and the numbers (counts, percentiles, first and last seen) that bear on the threshold.

## MCP sources

For each `mcp__` server ToolSearch found: load its tools with ToolSearch `select:`, search by symbol, feature name, PR title, and date range, and read hits in full. Use only read tools.

## Defensive code (add to any investigator)

When the target looks defensive (nil check, retry, timeout, rate limit, feature flag, panic or OOM guard), hunt for an incident behind it in your own source:

- Git: messages like "fix crash", "add guard", or a revert followed by "re-apply with …".
- Run files and notes: incident write-ups, "after X broke" entries near the commit date.
- Tracker: issues labelled bug or incident around that date.
- CI and runtime: failures or errors that stop after the commit.

If you find an incident, read the whole write-up; its follow-up actions often map straight to code. Several sources agreeing on the same incident is strong evidence.
