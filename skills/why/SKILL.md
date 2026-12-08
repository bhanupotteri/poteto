---
name: why
description: "Use for 'why does X work this way', 'why did we pick Y', design rationale, regressions, or where a threshold came from. Searches git, PRs, ADRs/design docs, run-file decisions, Obsidian notes and any MCP sources in parallel; returns a cited, confidence-rated answer. Use how for runtime behavior."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/why; adapted for Claude Code -->

# Why

Find the motivation behind code: what forces gave it its shape. `how` covers what the code does; `why` covers why it is that way.

Work as a careful, precise investigator. Keep what you know apart from what you infer. `references/epistemics.md` defines the confidence tiers; the synthesizer must follow it.

## 1. Pin the target and the question

The **target** is code, a pattern, a feature, or a named decision. The **question** is a rationale, a tradeoff, a motivating edge case, an outside constraint, dead code, or a history sweep.

If the target is vague, guess from the conversation (recent edits, open files, what was just discussed). State your guess in one line and proceed.

## 2. Anchor in code

Before spawning anything, collect: file paths and line ranges, key symbols, the last few commits touching the target, PR numbers, and linked issue or work-item IDs.

```bash
git blame -L <start>,<end> <file>
git log --oneline -20 --follow -- <file>
git log -1 --format=%B <commit>        # PR number: "(#123)" on GitHub, "Merged PR 123:" on ADO
```

Pull the PR for each substantive commit:

```bash
gh pr view <n> --json title,body,author,mergedAt,closingIssuesReferences,comments,reviews
```

This is the seed context for every investigator.

## 3. Investigate in parallel

Default to the full sweep. First run ToolSearch for `mcp__` tools and note any that hold evidence (docs, issues, chat, errors, metrics).

Spawn one investigator per category below, all in one message. One source per agent; never one agent for several.

- Agent `subagent_type: "general-purpose"`, `model: "sonnet"` (it needs Bash and MCP tools). Tell it it is read-only: no edits, commits, comments, or remote writes.
- Prompt: `references/investigator-prompt.md` + that category's section of `references/sources.md` + the seed context + the user's question. Add the "Defensive code" section of `sources.md` when the target looks defensive (nil checks, retries, timeouts, rate limits, feature flags, OOM or panic guards).

Categories:

1. **Source control** (always). git history, PRs and review threads via `gh` (or the tool a work kit names), code comments, tests. Best for rationale captured at review time.
2. **Written decisions** (always). `docs/adr/` and `docs/design/` in the repo, Decisions sections of run files in `~/.claude/runs/<repo>/` (including `archive/`). Best for choices written down before or while coding.
3. **Notes and tracker**. Obsidian vault at `~/obsidian/vault`, GitHub issues (jelly-fish), the tracker a work kit names. Best for the product or outside forcing function.
4. **CI and runtime**. `gh run` (jelly-fish) or the CI a work kit names, kubectl read-only (events, logs). Best when the code reacts to a failure, timeout or deploy problem.
5. **Data**. Read-only queries: `jellyfish_db` (jelly-fish) or the query tool a work kit names. Best for "where did this number come from".
6. **Each MCP server ToolSearch found** that holds evidence. One investigator per server.

Skip a category only with a written reason that goes into Sources Consulted. Two valid reasons: the source isn't available here (a gap, not a choice), or it is provably irrelevant (high bar, e.g. "no runtime path, so CI and runtime can't bear on it").

You may answer inline without the sweep only when the target is a single trivial commit whose PR already holds the full answer, and you've confirmed every other category would add nothing. Say so. This should be rare.

## 4. Synthesize

When all investigators are back, spawn one synthesizer: `subagent_type: "general-purpose"`, `model: "opus"`, read-only (it may read code and call MCP tools to spot-check citations). Give it the findings (including nulls and skips with reasons), the seed context, the question, `references/epistemics.md`, and `references/synthesizer-prompt.md`.

## 5. Present

Show the synthesizer's output. Light edits for clarity are fine. **Never reword the confidence language.**

Structure (from the synthesizer prompt): The Question, The Code in Question, What We Found, What We Can Reasonably Infer, Competing Hypotheses, What We Don't Know, Sources Consulted, Confidence Summary. Sources Consulted has one line per category, including empty and skipped ones with the reason.

If the question is a step toward changing the code, end with a constraint set for the change: **Preserve / Change / Avoid / Risk**.

Watch for recency bias: the latest commit is rarely the whole story. Current shape is usually many earlier decisions stacked up. Trace back.
