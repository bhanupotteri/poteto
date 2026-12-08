---
name: blast-radius
description: "Find what a change could break outside its diff, and prove the one fact it's safe because of by running real code. Use for 'blast radius of X', 'what could this break', or before shipping a small diff you don't trust."
---
<!-- ported from cursor/plugins pstack@23e4138 src/skills/blast-radius/SKILL.md; adapted for Claude Code -->

# Blast radius

Find what a change breaks somewhere else, before it ships. Listing callers is not the job; grep does that. The job is the breakage grep won't show.

## Prove it by running code

A writeup that sounds right proves nothing. Find the one or two facts the change's safety depends on, take each as far down this list as is cheap, and say where it stopped:

1. You said so. Worthless alone.
2. You cited a real `file:line`, or the library's own source.
3. You walked the failure step by step and showed it can't happen.
4. You ran a test or script that calls the real code and fails loudly if you're wrong.
5. You reproduced it in the running app.

Aim for 4 or 5. Level 4 is usually one small script that imports the library version the app ships and calls the exact function in question.

Stay read-only on remote envs. Use local tests (`go test ./pkg -run TestX`, a script in `/tmp`), SELECT-only DB reads, and `kubectl --context <ctx> get`, `describe` or `logs`. Never apply, delete, edit, scale, restart or exec. For jelly-fish, reproduce on the local cluster with `verify-jelly-fish`. If only a remote write would prove a fact, stop at level 3 and name the write.

## Steps

1. Read the change: the diff, the symbols it adds, changes and deletes, and what it now does differently that the diff doesn't spell out. Pull the PR and commits as `why` does.
2. Find the one fact it's safe because of, like "this call only drops cache entries that are already dead". If it holds, most risks clear at once. Spend your time here, not on a list of maybes.
3. Look where grep stops. Read library source at the pinned version (`go.mod`, lockfile) and any local patch. Work out when things run: goroutines, context cancellation, defer order, React effects and unmount. Follow what symbol search misses: API JSON, DB columns, migrations, wire formats, another language reading the same bytes, feature flags, env vars, k8s manifests, code three hops downstream.
4. Rate each risk by real likelihood and real cost. Keep confirmed risks; list cleared ones separately. Cite real `file:line`. An empty search is an answer, so say what you searched. Never invent a caller or an API.
5. Prove the one fact. Write the script or test, run it, paste the output.
6. For a big or wide change, ask the same question of background Agent runs on `opus` and `sonnet`, then merge. Different models catch different bugs.

## Hand back

- What it does, including the non-obvious part.
- The one fact it's safe because of, the level reached, and the proof output, or "unproven".
- Risks: how each breaks, `file:line`, likelihood and cost, how to check, with proof for the ones that matter.
- Cleared: what you checked and why it's fine.
- Before you merge: the cheapest test or repro that catches the real bug, including your script.

Write it per `unslop`, and strip anything private before it goes anywhere public.
