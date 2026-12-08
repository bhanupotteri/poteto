# Improve

**You own the finding and the proof. Success is less code and fewer layers, never more.**
Merges mattpocock's improve-codebase-architecture (scan, report, grill) with pstack's Refactoring (`refactor.md`).
Scope: the folder the user names, else the whole repo.

## 1. Scan (read-only)
1. Read the repo's AGENTS.md / CLAUDE.md, `CONTEXT.md` if present, and `docs/adr/`. An ADR is settled; only reopen it when the pain is real, and say so.
2. Fan out `Explore` agents (sonnet), one per area of the scope, in the background. Each looks for:
   - **shallow modules**: the interface is almost as big as the code behind it;
   - **one-caller wrappers** and **pass-through layers** that add a file to follow and nothing else;
   - **the same decision made in several places** (a flag, a format, a rule copied across files);
   - **dead code**, unused options, guards for cases that cannot happen;
   - **deep call chains**: more than 3 files to answer "where does X come from?";
   - **hard to test**: logic you can only reach through a heavy setup, or helpers split out "for tests" while the bugs live in the caller;
   - **comment noise** (hand that part to `comment-sicko` later, don't list every comment).
3. For each suspect, the **deletion test**: "If I delete this module and inline it into its callers, does the complexity collect in one place (good: it was shallow) or just spread out (keep it)?" Only "collects" survives.
4. Rank by how much easier the code gets to read per unit of risk. Each finding: files with `file:line`, the problem in one sentence, the change in one sentence, lines/files/layers it removes (estimate, labelled), risk, strength (Strong / Worth exploring / Speculative), ADR conflict if any.

## 2. Report
5. Write the HTML report per `references/improve-report.md` to `/tmp/improve-<repo>-<yyyymmdd-hhmm>.html` and `open` it. In chat: the top 5 as a numbered list, one line each, plus the path.
6. Ask: "Which ones? (e.g. 1, 3)". Stop here in both modes.

## 3. Shape (big picks only)
7. A pick that changes a module's interface or touches more than a few files: run the grill playbook on it first (decisions via `run-status decide`). A small pick goes straight to step 8.
8. Rejected for a lasting reason ("we need this layer for X")? Offer to record it as an ADR in `docs/adr/` so the next scan skips it. Skip for "not now".

## 4. Fix
9. Run `refactor.md` for each pick, in order. Each pick gets its own commits. `ship.md` when the user says.

**Reply:** per pick: what changed, the pin, the proof, lines/layers removed, anything reverted.
