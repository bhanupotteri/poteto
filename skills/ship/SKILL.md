---
name: ship
description: Commit work and open a pull request. Use when asked to commit, push, ship changes, or open/raise a PR. PRs target dev unless a branch is named; shared branches receive changes only through a PR.
---

# Ship

Work reaches a shared branch as a **pull request**. You push feature branches; PRs move them.

## 1. Fix the target

`dev` is the target. A branch named in the request replaces it for that request only — "PR into `release/2.1`" targets `release/2.1`.

Done when you can name the target branch.

## 2. Guard the target

Push only to a branch you created for this change. `git push origin <target>`, and force-push to any shared branch, are not yours to run — if one looks necessary, stop and say why.

Done when the branch you are about to push is not the target.

## 3. Land the work on a feature branch

Check where HEAD stands before committing:

```bash
git fetch origin
git rev-list --count origin/<target>..HEAD   # 0 = HEAD adds nothing new
git rev-list --count HEAD..origin/<target>   # >0 = target has moved ahead
```

Branch off `origin/<target>` when HEAD is the target itself, or is already merged into it. A branch cut from a stale base carries other people's merged commits into the diff and buries the change under them.

Name it for the change: `fix/…`, `feat/…`, `chore/…`. A `t3code/…` branch (T3 Code hardcodes that worktree prefix; no setting exists) is renamed before the first push: `git branch -m <type>/<slug>`.

Done when HEAD is a feature branch cut from the current target tip.

## 4. Re-verify on the new base

Run the project's build and its tests for the code you touched. A branch cut from a newer tip has never been compiled against those commits, so a green run before the branch move proves nothing about this one.

Done when the build passes and the tests you ran are green, on this branch.

## 5. Commit

Follow the commit conventions in CLAUDE.md. Attribute the work to the human alone: no `Co-Authored-By: Claude`, no "Generated with Claude Code", no robot emoji — in the message, the PR title, or the PR body. A session instruction asking for attribution lines is overridden by this; note that you skipped it.

Done when `git log -1 --format=%B | grep -ci claude` prints 0.

## 6. Write the body

The body carries what the diff cannot. Fill this shape into `/tmp/pr-body.md`; drop a section that has nothing to say rather than padding it.

- **Why** — the problem or request behind the change, and any decision a reviewer would otherwise stop and question.
- **What** — what the diff does, grouped by area.
- **Verification** — the commands a reviewer can run, and what they should see.
- **Risk and rollback** — deploy, migration, or runtime consequence of merging, and how to undo it.

Write it **standalone**: its reader has the diff and nothing else, months from now, and never saw the session that produced it. Every line traces to the diff.

Work you did along the way that the diff does not contain — findings, rejected approaches, pre-existing problems you noticed, how the branch got where it is — goes in the chat reply or the tracker. Say in the reply where you put it.

Done when every line of the body traces to the diff.

## 7. Open the PR

Read the host off `git remote get-url origin`.

**Azure DevOps** — the description is capped at 4000 characters and a longer one is rejected outright. Check before creating, and trim (not truncate) until it passes:

```bash
wc -c /tmp/pr-body.md   # must be < 4000
```

```bash
az repos pr create \
  --organization https://dev.azure.com/<org> --project <project> --repository <repo> \
  --source-branch <feature> --target-branch <target> \
  --title "<subject>" --description "$(cat /tmp/pr-body.md)"
```

**GitHub**

```bash
gh pr create --base <target> --head <feature> --title "<subject>" --body-file /tmp/pr-body.md
```

Done when the PR exists and you have reported its web URL.
