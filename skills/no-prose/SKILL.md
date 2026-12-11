---
name: no-prose
description: "Audit unstructured agent-facing prose, replace enforceable rules with code, types, lints, and tests, and prune remaining text by blinded ablation. Use for /no-prose."
disable-model-invocation: true
---
<!-- ported from cursor/plugins pstack@aa9d1df pstack/skills/no-prose/SKILL.md; adapted for Claude Code -->

# No prose

Audit unstructured agent-facing text in scope, replace enforceable rules with executable code, types, lints, or tests, and keep only prose that proves its value under blinded ablation.

Scope defaults to the repository root, or to the directories and files the caller names.

## 1. Inventory and classify

List every unstructured agent-facing file in scope, including `CLAUDE.md`, `AGENTS.md`, `.claude/skills/**`, `.claude/agents/**`, `.claude/commands/**`, and architecture or spec docs. For multi-file audits, record each file's byte size and total bytes before and after edits. Classify each individual claim, not just whole files, into restates code or types, mechanically enforceable, or irreducible judgment call.

## 2. Enforce first and delete dead prose

A rule that can be a lint, type, hook, runtime check or script becomes that, and only that: the instruction is the symptom. A rule that needs judgment stays as prose, made prominent, with an example of the failure.

1. Delete claims that restate code, types, package scripts, or rules an existing linter, compiler check or hook already enforces.
2. Convert remaining mechanically enforceable claims in scope into types, typed APIs, lints whose error messages name the replacement, hooks, or tests. Verify each new check fails on a real violation, then delete the replaced prose completely. Never leave duplicate prose beside the check.
3. Never delete an operational, runtime, or security rule based on a speculative sketch for code you did not inspect or edit. Keep operational, risk, and policy guardrails until real enforcing code exists and passes verification.
4. Shrink always-on root files such as `CLAUDE.md` and `AGENTS.md` to concise survivors that checks cannot catch. Keep task-specific judgment calls in on-demand skills or nested `CLAUDE.md` files instead of moving them into always-on root files.

If zero prose survives Step 2, or if you are reviewing a single short file whose only survivors are concise unencodable operational or policy guardrails, stop here and reply concisely without adding an ablation section or byte-count ceremony. When the caller only asked for an audit and pruned files across multiple docs, close with a brief next-step pointer to Step 3 for the surviving prose instead of padding the reply with an unrun plan.

## 3. Run a blinded ablation eval on surviving prose

Blinding rules for every candidate run:

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark` or `candidate` in any directory, branch, file or prompt the candidate sees.
- The candidate prompt reads like an organic user request: the goal, not the meta. Don't ask it which skills or files it used; grade that from transcripts and output shape.
- Don't tell a candidate other candidates exist.

Steps:

1. Pick 1 or 2 representative real tasks from the repository, each with an objective rubric and automated stress or probe tests.
2. Pre-register the prune rule before running any arm. For example, drop the larger text set unless its median beats the smaller set by at least 2 points with no probe regressions.
3. Run 3 fresh isolated replicates per condition on clean commits that differ only in the text under test. Each replicate is a fresh `poteto:poteto-agent` with `isolation: "worktree"` and `model: opus`, at most 3 at once:
   - Condition A has the full current instructions and skills.
   - Condition B has domain-only instructions.
   - Condition C has minimal root instructions only, with zero skills and zero extra docs.
4. Audit every run's raw transcript for actual file opens and leaks. Distinguish files the agent actually opened from files merely sitting in the system prompt, and flag any cross-condition read of git history, sibling branches, or other runs.
5. Grade blinded diffs and built artifacts only. Strip branch names, commit SHAs, and agent notes before grading. Score with automated probe tests first, then a separate judge agent on a different model from the candidates that sees outputs by sanitized label only. For pairwise comparisons, swap order across two passes and count flips as ties.

## 4. Report, prune by the rule, and encode failures

1. Report the scorecard across Conditions A, B, and C with medians, replicate spreads, probe pass rates, and byte sizes before and after.
2. List every doc and skill that was never opened, every leak or blinding defect found in transcripts or artifacts, and every case where extra text helped or hurt.
3. Delete every doc, rule, or skill that fails the pre-registered prune rule. Never rationalize keeping prose that missed the bar.
4. Convert every recurring failure mode seen across replicates into a test, type, lint or hook instead of adding new prose.
5. Remove every replicate worktree, branch and scratch file you made.
