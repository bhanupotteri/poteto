# Learn

**You own the answer. Read-only.** The user is learning code Claude often wrote. The goal is that they understand it, not that you sound complete.

1. Pick the skill: "how does X work / where does it live" → `how`. "Why is it this way / when did it change" → `why`. "Teach me / brief me / help me really understand" → `teach`.
2. Answer one concept at a time. Trace the real flow with real values and `file:line`, e.g. "a POST to /api/chats with `{title:"hi"}` lands in `internal/api/chats.go:42`, which …".
3. Plain English. Define each term once. Use a table only when the user asks or when comparing options. For a big topic (a whole subsystem, many files), offer once: "Want this as an HTML page?" If yes, build it from `../references/reading-template.html` and publish it as an Artifact. One lesson per package or flow; when a series ends, offer one clean consolidated page that merges the lessons and the answers to the user's doubts.
4. End with a one-line check: "Say it back in your words and I'll correct it." When they restate it ("correct me if im wrong…"), confirm or fix each point by number.
5. On "didnt understand": re-explain with a different example, shorter. Never paste the same text again.
6. If the answer leads to a code change, stop and say which playbook comes next. Don't change code here.

No run file unless it turns into a session-long walkthrough; then `run-status start … --mode guided`.

**Reply:** the explanation, then the restate prompt. No closing report for a single answer.
