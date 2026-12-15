---
name: context-handoff
description: Measure how full the Claude Code context window is and prepare a small task checkpoint so work can continue in one fresh conversation in the same project and checkout, instead of relying on compaction. Use when a long session nears its context limit, when a finished task hands over to a distinct next task, or when the user says "handoff now".
argument-hint: "[now]"
---

# Context handoff

Hand over one bounded task from this conversation to one fresh Claude Code conversation
in the same project, machine and checkout. Subagents return to their caller instead.

Current conversation: `${CLAUDE_SESSION_ID}`. Requested action: `$ARGUMENTS`.

## When to hand over

1. This conversation's task is done and a distinct next task is ready because the user
   asked for it. A backlog entry or your own idea is not a request.
2. Long unfinished work: substantial work remains and a fresh context would clearly
   help. Decide at the decision point below; finish in place when close to done.
   A conversation that is itself a successor hands over again only after it has
   added verified work of its own.
3. `now`.

No handoff for a follow-up, a question, a correction, a finished substep or an
acknowledgement alone: one task stays in one conversation. A finished task with
nothing else requested ends here with its result recorded.

Keep one writer per checkout. Writing a checkpoint leaves ownership here. After the user
releases the successor, this conversation stops writing in the checkout.

## Measure, do not guess

The decision point is about 60% of the context window. Measure it:

```bash
python3 -I -B ~/.claude/skills/context-handoff/context_usage.py ${CLAUDE_SESSION_ID}
```

It prints one JSON line from this session's own transcript, without a model request:
`{"used": <tokens>}`, the tokens of the newest request. Run it at work boundaries in
long work. Never estimate by summing past requests. State a percentage only against a
window size the session itself reports (for example 200k, or 1M for 1M-context models);
otherwise give the token count and say the percentage is unavailable.

Exit 1 prints `{"used": null, "code": "CONTEXT_..."}`: there is no trustworthy reading,
for example while a row is still being written or right after a compaction. Report the
code, keep triggers 1 and 3, and measure again at the next work boundary.

## Write a task-sized checkpoint

Finish or safely stop the current step and any job that can write to the checkout.
Then write one new small Markdown file in the project (next to the project plan if
there is one). It covers this task only:

- The task, its acceptance criterion and the user's latest instructions for it.
- The verified result or the exact next action; what passed, failed or was not run;
  open questions and failed attempts.
- Minimal evidence paths, constraints and approvals with their scope, dependencies.
- Running jobs or external conversations and how to resume them without duplicates.
- One pointer to the project plan. Do not copy the transcript, the backlog or rules
  that load on their own.
- The project path, machine, Git branch and HEAD, and a read-only check of the
  uncommitted files the next action depends on, with the exact expected values.
  If the successor cannot verify them, it stays read-only and reports the mismatch.
- No secrets and no unnecessary personal data.

Do not edit the checkpoint after writing it.

## Transfer

Give the user the checkpoint path and these steps, then end the turn:

1. Open one fresh Claude Code conversation in the same project and checkout. Ask it to
   read the checkpoint and verify the source state without writing, then report
   readiness or the exact check that failed.
2. This conversation stays out of the checkout meanwhile. The user releases the
   successor only after it has verified the checkpoint.
3. The successor records its result in the project plan or reports it directly. If its
   checkout or readiness is uncertain, do not hand over and do not open a second successor.

Never mark an unfinished task complete to end a conversation. Report only what was
observed: the checkpoint path, the measured trigger, the ownership state and the next
action.
