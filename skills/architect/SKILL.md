---
name: architect
description: "Sketch the smallest types, signatures and module shape before writing code, then implement against it. Use for /architect, 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/architect; adapted for Claude Code -->

# Architect

Sketch types, signatures and module boundaries with `not implemented` bodies and pseudocode. Get candidate sketches from several models, merge them, then code against the result. If the code proves the sketch wrong, scrap it and redesign.

The sketch is the smallest shape that works. Delete or reuse before adding. No speculative layers, wrappers, config or extension points. Few comments. Every sketch says what it leaves out on purpose.

Track the five phases below in a todo list.

## A. Ground

Run `how` on every system the new code touches; naming a file is not grounding. If the design changes ownership or layering, also run `why` on the current shape so its reasons become constraints. Skip only for greenfield work with nothing to integrate.

## B. Sketch

1. Spawn background Agent runs (`subagent_type: "poteto-agent"`), one each on `model: "opus"` and `"sonnet"`. Give each the task, the Phase A output, `${CLAUDE_PLUGIN_ROOT}/skills/architect/references/runner-prompt.md` as instructions, and its own workspace (`isolation: "worktree"` or a separate directory).
2. Require at least two structurally different candidates, even if the first looks fine: whole-shape alternatives, not tweaks. If runners converge, ask one for a different shape. At least one candidate is the smallest: fewest new types, files and lines.
3. Reject or revise any candidate with these red flags:
   - Shallow module: a big interface hiding little. Callers chain several methods for one operation, or options expose internal stages. A deep module is not a deep call chain.
   - Information leakage: one internal decision (representation, policy, wire format) lives in several modules, including public re-exports of wire types. Parse external data into domain types behind the interface.
   - Temporal decomposition: modules split by execution order (load, validate, save) instead of by the knowledge they own.
   - Pass-through method: forwards the same arguments to a same-shaped method without adding policy or adaptation.
   - Speculative layer: a single-implementation interface, wrapper, config knob or hook no current caller needs.
4. Prefer the candidate that hides the most behind the smallest public interface. On a tie, take the smaller diff.
5. Merge into one package shaped by `references/rationale-template.md`. Log the synthesis decision with `${CLAUDE_PLUGIN_ROOT}/skills/poteto-mode/scripts/run-status decide "…"`.

## C. Agree (opt-in)

By default go straight to implementation. Pause for sign-off only when the user asks ("with checkpoint", "show me first"). The sketch may land as its own commit. For adversarial pressure, run `interrogate` on it. If the user pushes back on the shape, re-ground and redo Phase B before writing more code.

## D. Implement

Fill in the bodies. The sketch is the contract. Surface deviations: if a function needs a parameter the sketch lacked, decide whether the sketch was wrong, a requirement was missed, or the code is overreaching.

## E. Scrap

If friction keeps coming that the sketch can't absorb, throw it out rather than bolting on fixes. Look for a pattern:

- the same workaround in unrelated places
- unrelated edge cases each needing a special branch
- escape hatches (`any`, casts, always-set optional fields) to compile
- needing a lock where the sketch said state wasn't shared
- callers needing the abstraction's internal rules
- two or more independent Phase D deviations of the same shape

A few edge cases don't condemn a design; complex data is not a complex design. To scrap, run `how` on what was built, redesign as if the new constraints were known on day one, make the new sketch smaller than the old one before it grows, and return to Phase B.

## Output

Caller's usage first, types derived from it. A small change gets one file of types and signatures; larger work gets a module map too. The rationale ships alongside.
