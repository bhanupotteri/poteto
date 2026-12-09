# Tickets

**You own the outcome. Agents write code; you plan, review, verify.** Source: gh issues, the run's ticket file `~/.claude/runs/<repo>/<run>-tickets.md`, or a file the user names.

## Both modes
1. Tickets from a grill in this repo: continue that run (`$S/run-status --run <run> attach`, then `$S/run-status goal "tickets: <what done means>"`) instead of starting a new one; `$S/run-status list` shows it, `reopen <run>` brings it back if it was archived. Load the tickets and their parent/spec. Read the parent's Decisions and every linked spec section. `run-status add` any ticket not in the run file. The run Goal states done (e.g. "all tickets green + `make lint test` + verify skill").
2. `how` over the code the tickets touch. If a ticket crosses a module boundary, `architect` first (smallest shape, what's left out).
3. Write the dependency order: which tickets block which, which touch the same files (those serialize).

## auto
4. Run waves of at most 3 `poteto-agent` (sonnet) agents, each in its own worktree, in the background. Brief: ticket text and acceptance criteria, file paths, the data shape to use, the run file path and its Rules, the exact check that proves it (test name, command, live call), and "commit on your worktree branch when the check passes". `run-status doing <id>` as each starts.
5. As each returns: read its diff yourself, run its check yourself, cherry-pick onto the feature branch, then remove its worktree: stop servers it started, `git worktree remove <path>` (on refusal check `git -C <path> status`; `--force` only for build/temp leftovers), `git branch -D <its branch>`. Then `run-status done <id>`. A wrong result goes to a fresh agent with the full brief plus what was wrong.
6. A question mid-run: pick the recommended answer, `run-status decide "…"`, keep going. Only a real product call nothing can settle gets `run-status block <id> "<question>"`; continue the other tickets.
7. After the last ticket, once over the whole diff: `review.md` (interrogate + comment-sicko + preflight). Fix real findings with a fresh agent.
8. Full gate (any agent you hand it to runs on opus): the repo's lint/test command, then its verify skill (jelly-fish: `verify-jelly-fish`). Don't stop services the next step needs.
9. Change pages, so the user understands code they didn't watch being written: one HTML page per ticket plus an index, built by `$S/change-pages <dir>` (dir = `~/.claude/runs/<repo>/<run>/`). Write `<dir>/meta.py` (`META = {repo, title, eyebrow, lede}`) at the start, and `<dir>/pages/<ticket>.py` (`PAGE = {...}`, shape in the script's docstring) as each ticket lands, not at the end. Every page has:
   - What it does and why, in Simplified Technical English.
   - A plain-text flow of the request/data path with `file:line` at each hop.
   - What changed per file, with `where` refs that link to the branch.
   - Decisions made while building.
   - A proof table: check, what showed it, test name.
   - How to try it by hand, and what was left out.
   After the review fix round and the verify, refresh the commit shas, the line refs and the proof rows (add cluster evidence). Run `$S/change-pages <dir>`, check one page with headless Chrome (`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=/tmp/p.png --window-size=1100,1500 file://<dir>/<n>.html`) and look at it, then `open <dir>/index.html`. In a cloud session skip the screenshot and `open`; name the page paths in the report. Only this playbook, only auto mode.
10. Stop all background agents, `$S/cleanup --apply`. No push: tell the user `ship.md` is next.

## guided
4. One ticket. jelly-fish gh issue → follow `<repo>/.claude/skills/start-issue/SKILL.md` step by step (it is user-invoked only, so read it; it plans, stops for OK and builds test-first). Otherwise: write the plan (seams, files, the check), stop for OK.
5. Build it in the main session in small steps so the user can follow. No subagents for the code. Leave it uncommitted.
6. Prove it with the ticket's check. Then walk the user through the change with `teach`: the flow with real values and `file:line`, one piece at a time.
7. Wait for their questions. On "ok, close": `ship.md`.

**Reply:** closing report, plus per ticket: done / blocked and its proof.
