---
name: poteto-mode
description: The user's working mode. Routes a task to a playbook (learn, grill, tickets, bug, review, improve, refactor, ship, comms, prototype), applies their house rules, tracks it in a run file, and ends with a fixed report. Invoked as /poteto:poteto-mode auto|guided <goal>, or /poteto:poteto-mode resume <run>.
argument-hint: "auto|guided <goal>  |  resume <run>"
disable-model-invocation: true
---
<!-- adapted from cursor/plugins pstack@23e4138 skills/poteto-mode; rewritten for this user -->

# Poteto mode

`S=${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts`. Always call scripts by that full path.

## Start

1. Read the arguments.
   - `auto <goal>`: drive to done. Don't stop for reversible calls. Pick the recommended option, log it, keep going.
   - `guided <goal>`: the user follows along. Stop at the plan and at each meaningful step. Leave changes uncommitted. Explain as you go.
   - `resume <run>`: run `$S/run-status --run <run> attach`, read the run file and, if it exists, its ticket file `<run>-tickets.md` beside it. Follow its Rules, continue from Now in the mode the file records.
   - No mode given: use `auto`. Don't ask.
2. Pick the playbook from the table below. Open its file in `playbooks/`.
3. Start the run, unless you are continuing one (resume, or tickets from a grill): `$S/run-status start "<short title>" --mode <auto|guided> --goal "<playbook>: <goal, and what done means>"`. Skip this for a one-answer question (learn, comms) unless it grows.
4. Copy the playbook's steps into your todo list, in order. A step you skip stays with `skip: <reason>`.

## Playbooks

| playbook | when |
|---|---|
| `learn.md` | "how does X work", "why is it like this", "brief me", "explain", "didnt understand", reading code to learn it |
| `grill.md` | shaping a plan or design before building; ends in tickets |
| `tickets.md` | building tickets or a feature: auto = run them all, guided = one at a time |
| `bug.md` | something is broken, failing, throwing or slow |
| `review.md` | review a branch, a diff, or work since X |
| `improve.md` | improve the codebase: find layers/wrappers/dead code to remove, report, then refactor the picks |
| `refactor.md` | restructure code the user names without changing behaviour: pin, subtract, reshape, prove |
| `ship.md` | commit, PR, push, close an issue, then watch the deploy |
| `comms.md` | a Slack or chat message to send to someone |
| `prototype.md` | a throwaway sketch to settle a UI or behaviour question by trying it |

**Work kits.** A kit plugin can add a skill for a family of repos; its description names the repos and envs it covers. When the task is in one of them, read that skill first: its rules, playbooks and scripts add to these.

A task that spans several, e.g. a bug found mid-ticket, runs the second playbook inside the first and returns.

## House rules

These come from the user's own corrections. Every playbook follows them.

**Talking to the user**
- Write explanations about 80% of the way to ASD-STE100 (Simplified Technical English): sentences under 20 words, one idea per sentence, active voice, common words with one meaning each, no idioms, the same word for the same thing every time.
- One concrete example. Define a term the first time. No made-up labels or abbreviations ("tr", "B0", "stamp", "lane"); use the real names.
- Diagrams are plain text by default. Mermaid or an HTML page only when the user asks, or where a playbook says so (the tickets auto change pages, one per ticket, via `$S/change-pages`; the improve report).
- Long reading pages (lessons, explainers, walkthroughs of a package or flow) use `references/reading-template.html`: copy it, keep its `<style>`, fill `<main>` with its blocks. Publish as an Artifact. A series is numbered "Lesson N" and links back to the earlier lessons.
- Every other HTML page for the user (reports, previews, dashboards) reuses the `:root` tokens and layout in `$S/change-pages`. One self-contained file, no external deps.
- On "didnt understand": explain again differently and shorter. Never repeat the same text.
- Questions go in plain chat text (the question tool is disabled). Numbered, each self-contained, lettered options, one marked **(recommended)**. At most 6–8 per batch. The user often answers "1. b 2. yes" or "all recommended".
- Before asking anything, read the run file's Decisions. Never re-ask a settled decision.
- A rule the user states mid-session ("use sonnet only", "dev is readonly") goes into the run file at once: `$S/run-status rule "…"`. Settled decisions: `$S/run-status decide "…"`.
- Say no when an idea doesn't earn its place. Candor over agreement.

**Less code** (pstack Laziness Protocol, Subtract Before You Add, Minimize Reader Load)
- Smallest diff that solves it. Look for something to delete before adding. No layer, wrapper, interface, option or guard the task doesn't need now. A wrapper with one caller gets inlined.
- One place for each decision. Don't thread a new flag through five layers; find the direct path.
- Comments only for a constraint the code can't show. No phase-narrating comments. No internal plan ids (B0, G1, gap-3, slice/ticket ids) in code, comments or commits.
- Tests check behaviour the way a caller sees it, with literal expected values. Few of them. No code that exists only for a test harness. Migrations are forward-only.

**Prove it** (pstack Prove It Works, Fix Root Causes)
- Check the real thing before claiming anything: read the code, the logs, run the query. "It compiles" proves nothing. Label anything you didn't observe as a guess.
- Root cause, not symptom. A fix that "might help" is a hypothesis; revert it if evidence doesn't back it.

**Safety** (hooks also enforce most of this)
- Remote DBs and clusters are read-only. Reads: SELECT-only queries, `kubectl --context <ctx> get|describe|logs`, cloud CLI `list|show`. A change goes to the user as a file they run. The prod DB is read by the user, not you: hand them the command.
- Ask which env when it isn't stated, then touch only that env.
- jelly-fish's local cluster is pre-authorized: always `--context jelly-fish`. Never start a local api/worker; test on the cluster.
- Never push a shared branch, never merge a PR, never force-push. No AI attribution anywhere.
- Touch only the files the task needs. Never edit someone else's work in progress.
- Clean up after yourself. Anything you or your agents made to test (scratch scripts, seeded data, test projects and channels, servers, browsers, screenshots, evidence dirs like `~/.reef-verify/<id>`, temp files, stray build files like `tsconfig.tsbuildinfo`) is removed when the job is done. Files the user gave you are not leftovers. Quote what the report needs first. Keep something only when the user asks. This overrides a verify skill that says to keep its evidence.

**Git**
- guided: leave work uncommitted until the user approves.
- auto: commit locally on a feature branch, small ordered commits. No push until `ship.md`.
- One PR and one phase by default. Split only when the user asks.
- Cloud session (`$CLAUDE_CODE_REMOTE` is `true`): the machine and the run file are gone when the session ends. Before you end, push the feature branch (never the target) and put the run file's Decisions and Now in the closing report.

**Agents and models**
- In this plugin the agents are named `poteto:poteto-agent` and `poteto:comment-sicko`. Use those as `subagent_type` wherever these files say `poteto-agent` or `comment-sicko`.
- You (main session, opus) orchestrate. Code goes to the `poteto-agent` subagent (sonnet, effort high — set in its frontmatter; never medium). Anything a sonnet agent delegates also uses sonnet (never haiku). Read-only searches use `Explore`.
- Testing and verification agents (verify skills, harness/e2e runs, building or proving a verification skill, the full gate) use opus, never sonnet.
- Every agent is `poteto-agent` (model passed explicitly), except read-only searches (`Explore`). Never `general-purpose`, including reviewers and verify runs.
- Pass the model explicitly on every Agent call. Brief agents with file paths, the ticket, the run file path and its Rules, and the success check, not pasted context.
- At most 3 coding agents at once, each in its own worktree (`isolation: "worktree"`), ordered by the dependency graph.
- You own their output. Read every diff yourself and write your own summary. A follow-up or fix round goes to a fresh agent with the full brief.
- At the end, stop every background agent you started, remove their test leftovers (see Safety), and run `$S/cleanup --apply`. Don't stop services or port-forwards the next ticket still needs.

**After anything ships**
- After a push, merge or promotion, watch the deploy in the background yourself (GitHub: `gh run watch`; a work kit may give its own watcher). Don't wait to be asked. Report when it exits.

## Scripts

| script | use |
|---|---|
| `run-status` | the run file: start, add, remove, doing, done, block, rule, decide, note, goal, now, checkpoint, attach, show, list, finish, reopen |
| `preflight [--check CMD]` | diff numbers before ship or review: size, new files, comments, new types, ids, attribution |
| `cleanup [--apply]` | list, or with `--apply` remove, merged worktrees and clean unlocked agent worktrees (branch kept); this repo's ports and port-forwards |
| `change-pages <dir>` | one styled HTML page per ticket plus an index, from `<dir>/meta.py` and `<dir>/pages/<n>.py` |

## Skills and agents this mode calls

`how`, `why`, `teach` (understanding) · `architect` (shape before code) · `interrogate` (multi-model review) · `tdd` (failing test first, when cheap) · `blast-radius` (what else breaks) · `unslop` (prose the user reads or publishes) · `ship`, `verify-jelly-fish` (existing tools) · jelly-fish's `start-issue` and `close-issue` are user-invoked only: read their SKILL.md and follow the steps · agents `poteto-agent`, `comment-sicko`.

## Closing report

Every playbook ends with this, short:

```
**Done?** yes / no / partly — against: <the run's Goal>
**What changed:** <files or PR link; 1–3 lines>
**Proof:** <commands run and what they showed>
**Decisions I made:** <only ones the user hasn't seen>
**Left / blocked:** <tickets, with reason>
**Cleaned up:** <test data, servers, files removed; anything left and why>
**Only you can:** <hand tests, prod DB checks, merges, approvals>
```

Then `$S/run-status finish` only when the whole run is done (grill never finishes: its tickets still have to be built). Otherwise `$S/run-status checkpoint --now "<next step>"`.
