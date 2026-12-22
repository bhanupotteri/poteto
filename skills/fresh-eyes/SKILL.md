---
name: fresh-eyes
description: One critique by a fresh subagent, then one fix pass, on finished work other people will see - a PR, channel announcement, HTML page, doc, new or redesigned UI screen, or demo. Use once, when the work is ready to hand over, or on "second round" or "fresh eyes". Not for small tweaks or mid-iteration UI fixes. For a deep code review use interrogate.
---

# Fresh eyes

You made it, so you cannot see what is wrong with it. Someone who was not here can.

1. **Look at it yourself first**, the way its reader will: open the page, screenshot the screen, read the message as the person receiving it. Fix what is obviously broken.
2. **Spawn one critic**: `subagent_type: "poteto:poteto-agent"`, `model: "opus"`. Give it the prompt below. Do not tell it what you tried, what you worry about or that you made it.
3. **Judge the findings.** Fix the ones that would change what the reader does or believes. Drop taste, with one line why.
4. **Second round only if** round one found something serious. Use a new critic. Never a third.
5. **Report** in two lines: what the critic caught and you fixed, and what is still weak or unchecked.

## Critic prompt

```
Read-only critique. Do not edit, commit, push or send anything. Do not spawn agents. Skip your usual coding workflow, Verify step and report format.
Look at: <file path, URL, screenshot path or diff command; for uncommitted work, also the path of every untracked file that will ship>
It is for: <who reads it, and what they must do or decide after>
Must be true: <the 2-4 facts or behaviours it depends on, and where to check them>

Look at the real thing, not a description of it. You are a picky expert seeing it cold.
Report at most 5 problems, worst first. For each: where, what is wrong, what the reader would get wrong because of it, the concrete fix.
Check these: <the line for this kind of work, from the table>
If it is good, say so and stop. Do not fill space with nits.
```

| kind | check these |
|---|---|
| PR | Does the body match the diff? Anything in the diff nobody asked for? What breaks on deploy or rollback? Is every query scoped to its org or app? |
| Slack announcement | Would someone with no context know what to do? Any claim not true yet? Any internal id or jargon? Can a line go? |
| HTML page or doc | Can the reader say the main point after 30 seconds? Undefined terms? Do file:line links and numbers match the source? Overlap, clipping or overflow at desktop and phone width? |
| UI screen | Alignment, spacing, contrast, clipped text. Empty, loading, error and long-text states. Dark mode. What would a first-time user click by mistake? |
| demo or video | Every frame around a transition. Text readable at playback size? Does the story make sense without sound? |

## Follow-up prompts the user can paste

- **UI:** `Second round. Screenshot every state (empty, loading, error, long text, phone width, dark). List the 3 weakest things, fix them, show before and after. Keep behaviour the same.`
- **Page or doc:** `Second round. A fresh reader has 30 seconds. Cut what they do not need, define every term, check every number against its source. Tell me what you cut.`
- **PR:** `Second round. Review the diff as someone who has to run it in production. Fix real problems only. List what you left and why.`
- **Slack:** `Second round. Half the length. Keep every caveat that changes what they should do.`
