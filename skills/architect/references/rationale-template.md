<!-- ported from cursor/plugins pstack@23e4138 src/skills/architect/references/rationale-template.md; adapted for Claude Code -->

# Rationale template

One page alongside the type sketch. Sentence-case headings. Replace each note with content.

## Problem

One paragraph: the goal, what makes the shape non-obvious, and the constraints Phase A found (types to interoperate with, callers we can't break, invariants crossing our boundary).

## Usage (caller's view)

Write first. The quickstart a consumer reads plus two or three realistic call sites: imports, calls, return values. Shape derives from this. When they disagree, change the sketch.

## Shape

Data structures first, then how data flows through the signatures. Name the load-bearing decisions, the invariants types encode, and where validation lives. Say what the interface hides, what callers still see, and why it is no bigger than needed. One clause of reason per decision.

## Left out on purpose

Layers, options, cases or abstractions a reader might expect but this design does not build, one line each on why.

## Synthesis decision

The base candidate and why, what came from each other candidate, and what was rejected and why.

## Tradeoffs accepted

Bullets of "we accept X in exchange for Y", including anything a reader might mistake for an oversight.

## Alternatives considered

Required. At least one other shape and why it lost, judged on what it exposes to callers and what it hides. One is enough when constraints forced the answer ("the only viable shape because…"). Different shapes, not variants, and not the other runners' candidates.

## Open questions and risks

Phrased as questions for the user.

## Next step

The first thing to build, in one sentence.
