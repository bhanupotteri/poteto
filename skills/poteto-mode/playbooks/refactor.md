# Refactor

**You own the contract. The structure changes. The behaviour does not.** (pstack Refactoring)
A feature adds behaviour and a bug fix corrects it. A refactor does neither.
Scope: the code the user names. If a scan found the target, `improve.md` runs this playbook for each pick.

1. **Split first.** A real bug or a missing feature found on the way gets its own ticket (`bug.md`, `tickets.md`). Ship the structure change first, against the pin. A redesign is named as one and goes to `grill.md`. Large or cross-cutting work goes to `grill.md` first.
2. **Pin the behaviour** before anything moves. Use `how` over the area to learn the contract. Then pin it with an existing test that covers it, a characterization test, a snapshot, or a before/after output script. No coverage: write the pin first. Type check and lint are not a pin.
3. **Name the missing structure.** Branches or synced booleans spread across files become one data structure: a state machine, a typed model, a map or union, a reducer. Keep plain code when its shape is clear, local and unlikely to grow. The reshape must delete branches or invalid states, not add indirection.
4. **Name the target shape**: module layout, types and call graph, as if you built it today with what you know now. Data shape before logic. If two actors share state, ask what happens when one changes it. If the target crosses a function boundary, run `architect` first.
5. **Subtract before you add.** Delete dead code, one-caller wrappers, duplicate checks and orphan references first. Then make the smallest change that reaches the target. A cleanup that "might help" gets reverted.
6. **Move in small steps.** Each step: pin green, one change, run the pin, next.
   - API change: migrate every caller and delete the old API in the same change. No shims, no old-and-new paths.
   - Delete tests that only protect the old implementation. Update the rest to the new contract.
   - Check every rename against the real files (`rg` for strings, docs, back-references). Renames miss these silently.
   - auto: mechanical edits go to `poteto-agent` with the files, the names being moved and the pin. guided: in the main session, uncommitted.
7. **Prove nothing changed** on the real thing: the pin, the repo gate, and the verify skill where runtime code changed (jelly-fish: `verify-jelly-fish`). For a larger reshape, add an equivalence check: a script that diffs old and new output, or a recorded baseline replayed against the new code.
8. **Is it easier to read?** Test: can a new reader answer "where does X come from?" and "what can change X?" in 30 seconds? Count layers and mutable state before and after. `$S/preflight` for lines +/−. Not easier: revert it and say so.
9. **Commits in order**: the subtraction, then the reshape, then any follow-on cleanup. Each one green on its own. `ship.md` when the user says.

**Reply:** the structure that changed, the pin, the equivalence proof, the reader-load change (layers, state, lines), what shipped, what was reverted. No new behaviour.
