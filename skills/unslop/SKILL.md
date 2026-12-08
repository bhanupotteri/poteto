---
name: unslop
description: "Cut AI tells from prose the user will read or publish: commit messages, PR text, Slack drafts, docs, explanations. Use before writing any of these, or when asked to 'unslop', de-AI or tighten text."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/unslop/SKILL.md; adapted for Claude Code -->

# Unslop

Scan for the patterns below and rewrite. Keep the meaning and tone. Rule numbers are stable ids other skills cite; gaps are removed rules.

## Content

3. **-ing tails.** "highlighting…", "ensuring…", "showcasing…", "fostering…". Delete, or back with a real source.
5. **Vague attributions.** "Experts believe", "Some argue". Name the source or delete.

## Language

7. **AI vocabulary.** Additionally, crucial, delve, enduring, enhance, fostering, garner, interplay, intricate, landscape, pivotal, showcase, tapestry, testament, underscore, vibrant. Use plain words.
8. **Fancy "is".** "serves as", "stands as", "boasts", "features" become "is" or "has".
9. **"Not just X, but Y."** State the point.
10. **Rule of three.** Use the natural count, not forced threes.
11. **Synonym cycling.** One name per thing, repeated.
12. **False ranges.** "From X to Y" when X and Y aren't on one scale. List the topics.

## Style

13. **Em dashes.** None. Use a period or comma, not parentheses, en dashes or hyphens as substitutes.
14. **Colon as connector.** Fine before a list or example, not to join clauses. "Coming from automation: you describe conditions" becomes "Describe when the scheduler should fire in plain English."
15. **Bold overuse.** Don't bold every name or acronym.
16. **Inline-header lists.** "**Performance:** Performance improved…" becomes prose. A bold lead-in ending in a period, followed by new detail, is fine.
17. **Title case headings.** Use sentence case.
18. **Decorative emojis.** Remove.
19. **Curly quotes.** Use straight quotes.

## Chatbot artifacts

20. **Chatbot phrases.** "I hope this helps!", "Let me know if…", "Certainly!", "Found the smoking gun!" Remove.
22. **Sycophancy.** "Great question! You're absolutely right!" Answer directly.

## Filler

23. **Filler.** "In order to" becomes "to", "due to the fact that" becomes "because", "it is important to note that" goes.
24. **Hedging.** "Could potentially possibly be argued that it might" becomes "may".
25. **Generic conclusions.** "The future looks bright." State a plan or fact.

## Jargon

26. **Metaphor nouns.** Substrate, wedge, vector, locus, vantage, nexus, primitive, harness, surface ("API surface"), bedrock, scaffolding, modality, paradigm, gold-plating, ratchet, evacuate, endgame, north star, flywheel. Use the concrete word: "base", "add", "way", "more than the job needs", "a limit that only tightens", "move out", "the last phase".

## Plain speech

27. **Mechanism, not feeling.** "SQL you can read" names a feeling; "`.toSQL()` returns the exact string sent to the database" names the mechanism. Cut a sentence you can't restate as an instruction, fact or number, or that could sit unchanged in another project's docs.
28. **Dense sentences.** If the reader backtracks, split it. One idea per sentence.
29. **Active voice.** "The file is parsed by the loader" becomes "the loader parses the file". Passive only when the actor is unknown or irrelevant.
30. **Adverbs.** "Runs quickly" becomes "is fast" or the number. An adverb propping up a verb means the verb is wrong.
31. **Plain words.** Utilize and leverage become "use", facilitate "help", numerous "many", "in the event that" "if".
32. **Mannered prose.** Aphorisms ("wire it or delete it"), rhetorical fragments, personified code ("the plan holds it"), figurative verbs ("rides along"). Use the literal phrase.
33. **Over-compression.** Arrows, symbol-speak and private abbreviations make the reader decode. "Parser rejects bad date → exit 2, no write" becomes "The parser rejects a bad date, exits with code 2, and writes nothing." Docs, PR text and Slack drafts get whole sentences. Chat replies and commit messages follow the user's global rule (extremely concise, grammar may go) but still spell out arrows and abbreviations.
