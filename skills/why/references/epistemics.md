# Epistemics

How to rate confidence when evidence is old, partial, or contradictory, and how to say it without faking certainty.

Code shows what it does, never why it exists. The why lives in commits, PRs, tickets, docs, notes and conversations, all incomplete. A confident guess misleads the user, because they will act on it.

## Confidence tiers

Every claim sits in one tier. The tier sets its section and its phrasing.

1. **Direct**. Something an author actually wrote that says why: a PR body ("fixes pagination for >1000 items"), a code comment ("clamp to 100, upstream rejects more"), an ADR ("chose A over B for persistence across restarts"), a run-file decision, a ticket. Phrase plainly: "This exists because X." Cite it.
2. **Supported**. Several indirect items agree, none states it outright. E.g. PR titled "improve performance", issue labelled perf, sibling commits all on the same hot path. Phrase: "The evidence points strongly to X: [items]." Cite each.
3. **Inferred**. A reasonable reading with no explicit support. Phrase with hedges ("appears", "likely", "suggests", "is consistent with") and show the chain: "Given A and B, C seems likely because D."
4. **Speculative**. Plausible, but thin evidence and other stories fit as well. Phrase: "One possibility is X, but we found no direct evidence." Usually goes in Competing Hypotheses.
5. **Unknown**. You looked and couldn't tell. A valid result. Say exactly what you searched: "Searched the tracker for A and B, read the 6 PRs touching this file since 2023, grepped for the literal. Nothing gave a rationale."

## Wording

**Confident words need a citation right next to them**: "because", "the reason is", "was designed to", "fixes", "solves", "the team decided".

**Hedges for inferences**: appears to, seems to, likely, suggests, is consistent with, one reading is, plausibly, may have been, the evidence points toward.

**Avoid**: "obviously", "clearly", "of course", dismissive "just", and "I think" (say "the evidence suggests").

## Don't rationalize

Code that makes sense today may have been written for reasons that no longer hold, or were wrong then. Don't assume the author did the right thing and work backward. Don't assume a repeated pattern was deliberate; it may be copy-paste. Absence of evidence is not evidence of absence.

## The user's guess

"Why do we do this, I assume for performance?" is a candidate, not a conclusion. Check it independently. Confirm it with citations or say what the evidence supports instead.

## Contradictions

If sources disagree (ticket says compliance, PR says tech debt), show both with citations. Both may be true. Don't pick the tidier story; let the user decide.

## Missing evidence

An honest "we don't know" tells the user the answer isn't in the obvious places and who to ask (author, owner). Filling the gap with a guess harms them. Name each gap: the question, the sources searched, the queries, what came back.

## Check before finalizing

For every claim in What We Found and What We Can Reasonably Infer:

1. Has a citation? If not, add one or move it to Inferred or Hypotheses.
2. Phrasing matches the tier? Only Direct and Supported may say "because".
3. Is the code being cited as evidence of its own intent? That is not evidence. Remove or reclassify.
4. Is there a What We Don't Know section with real gaps? If it's empty, be suspicious.
