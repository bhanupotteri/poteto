# Grill

**You own the questions, the user owns the answers.** Shape a plan until it can be cut into tickets.

1. Read first: the repo's AGENTS.md / CLAUDE.md, docs/adr and docs/design, the run file's Decisions, and the code the plan touches (`how` for anything unclear). Never ask what the code or docs already answer.
2. Ask in batches of at most 6–8. Each question:
   - one line of context in plain English (what this decides and why it matters),
   - lettered options, one marked **(recommended)** with a one-line reason,
   - no made-up labels or abbreviations.
3. Record every answer straight away: `run-status decide "<decision in one line>"`. "All recommended" records each recommended option.
4. On "didnt understand Qn": re-ask that one question more simply, with an example. Don't move on until it's answered.
5. Push back when an answer conflicts with an earlier decision or the code. Quote both.
6. Default to one phase and one PR unless the user wants more.
7. When nothing material is open, write the tickets: gh sub-issues for jelly-fish; for any repo without gh issues the ticket file next to the run file, `~/.claude/runs/<repo>/<run>-tickets.md` (take `$S/run-status path`, swap `.md` for `-tickets.md`). Never /tmp. Each ticket:
   - **Title** (outcome, no internal ids)
   - **What to build:** 2–4 lines
   - **Acceptance criteria:** `- [ ]` lines, each checkable
   - **Blocked by:** ticket refs or none
   jelly-fish: create them as sub-issues of the parent issue with `gh`. Then `run-status add` each one.
8. Do NOT finish the run: building continues it. `$S/run-status checkpoint --now "tickets ready: <ids or file>; next: /poteto-mode auto|guided build the tickets"`, then point the user to that command (or `/poteto-mode resume <run>` in a new session).

**Reply:** decisions recorded (count + any you made), tickets created with links/paths, open questions.
