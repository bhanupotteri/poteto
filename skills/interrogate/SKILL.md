---
name: interrogate
description: Adversarial multi-model review of a branch or diff on two fixed axes, Standards and Spec, plus correctness and design. Use for "interrogate", "review this branch/PR", "adversarial review", "challenge this", "tear this apart", "find blind spots".
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/interrogate/SKILL.md; adapted for Claude Code -->

# Interrogate

Three reviewers on different models attack the same change with the same prompt. The signal comes from model diversity, not assigned personas. You (the orchestrator) judge and synthesise. The deliverable is a ranked verdict. Do not apply any fix.

Every review covers two axes, always:
- **Standards**: does the code follow the repo's documented rules (AGENTS.md, CLAUDE.md, docs/style.md, ADRs, ~/.claude/CLAUDE.md)?
- **Spec**: does the code do what the ticket or issue asked, no less and no more?

On top of those, reviewers hunt correctness, root-cause, design and security problems.

## 1. Scope

- Base: the ref the user named; else `origin/dev`, then `origin/main` (preflight's default).
- Diff: `git diff $(git merge-base <base> HEAD)`. This includes uncommitted work. Commits: `git log --oneline <base>..HEAD`.
- If the user pointed at specific files or a diff, review that instead.
- Stop here if the base does not resolve or the diff is empty.

## 2. Spec and standards sources

Spec, first match wins:
1. A path, issue or ticket the user named.
2. Issue refs in commits or the branch name: `gh issue view N` (GitHub), or the tracker a work kit names.
3. The active run's Goal and Tickets in `~/.claude/runs/<repo>/*.md`; `docs/design/`.
4. None found: ask the user in plain chat. If there is none, the Spec axis judges against the stated intent and says "no spec".

Standards: list every file that documents how code is written here (AGENTS.md, CLAUDE.md, files they link such as docs/style.md, relevant `docs/adr/`), plus `~/.claude/CLAUDE.md`. A repo rule beats the global one.

## 3. Intent

Write one paragraph: what the change is for, from the spec, commits, PR description and code. If you are unsure, ask the user before spawning anything.

## 4. Spawn reviewers and preflight, in one message

Fill `references/reviewer-prompt.md` with the intent, spec text, standards file list and the diff. Send that same prompt to two Agent calls, all with `subagent_type: "poteto-agent"` and `run_in_background: true`. Say "read-only review: do not edit, commit or push" at the top of the prompt:

| Reviewer | `model` |
|----------|---------|
| A | `opus` |
| B | `sonnet` |

If the Agent tool rejects a model, rerun that reviewer on `opus` and say so in the verdict.

In the same message, run in the background:

```
${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/preflight --base <base> [--check "<repo check cmd>"]
```

Pass `--check` with the command the repo's AGENTS.md says to run before done (jelly-fish: `make lint test`). Any `FAIL` line from preflight (internal ids, AI attribution, failed check) is an Act on finding.

## 5. Synthesise

When all reviewers are back:
1. Merge duplicates: the same issue described differently is one finding. Note which models raised it.
2. Consensus (2+ models independently) is the strongest signal. Lone findings still count, weighted lower.
3. Note where one model says the opposite of another.

## 6. Judge

You are the lead reviewer, a pragmatic senior engineer, not a neutral aggregator. Reviewers saw a diff and a paragraph. You know what was tried, the constraints outside the code, and what is temporary. Filter hard:
- **Nitpick gravity.** Reviewers inflate nits to fill space. If one returned only nits, the code is probably fine on that front. Say so.
- **Hypothetical vs actual.** "What if this is nil?" counts only if a real caller can pass nil. Trace the call site.
- **Premature abstraction.** Extract or add an interface only if the code must change in a second way now.
- **"I would have done it differently"** is not a finding unless it shows a concrete problem. Dismiss and say why.
- **Missing context.** Dismiss findings on code the change did not touch, or patterns that match the rest of the codebase.
- **Take the hits.** Keep findings with a concrete execution path, consensus, or that make you think "...yeah, actually". Never wave off security or correctness findings lightly, even from one model.

Bucket every finding:
- **Act on**: real correctness, security, standards or spec problems. Would block a real PR. More than 5 means you are not filtering hard enough.
- **Consider**: legitimate, but the cost of fixing now is unclear.
- **Noted**: valid but not actionable now.
- **Dismissed**: wrong, nitpicky, or missing context. One line why. This lets the user overrule you.

## Output

```
### Intent
> <paragraph>

### Preflight
<diff size, new files, added comment lines, new types/funcs, internal ids, attribution, uncommitted, check result: the script's numbers>

### Reviewers
- A opus: N findings   - B sonnet: N   (note any fallback)

### Act on
1. [Spec|Standards|Correctness|Design|Security] <title> - `file:line`
   Fix: <concrete change>. Raised by: <models>. Why: <one line>.

### Consider
<same shape, plus the tradeoff>

### Noted
- <one line each, with file:line>

### Dismissed
- <finding> (<models>): <why>

### Axes
- Standards: N findings, worst: <title or none>. Checked: <files>.
- Spec: N findings, worst: <title or none>. Source: <issue/path or "no spec">.

### Agreement
<where models agreed or split, and what that says>
```

Rank within each bucket by severity, then consensus. Every finding outside Dismissed has a `file:line` and a fix concrete enough to apply without asking.
