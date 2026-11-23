---
name: req-chex
description: R.E.Q. + C.H.E.X. - the required checks before work. Use at the start of any task, when resuming earlier work, when the user asks how something was done before, uses a project term or acronym you do not know, or asks "did we decide X". AgentsView session history is checked first, before local searches, before building anything new, and before asking the user.
---

# R.E.Q. + C.H.E.X.

REQ = you are REQUIRED to give these your attention. CHEX = the checks to good work. Run them in this order.

## 1. What just happened
The session-start block `== R.E.Q. + C.H.E.X. G.I.S.T. ==` lists the newest sessions of this project. Open the newest
one with the AgentsView MCP (`get_messages`, newest first) and read the user's last asks and the agent's last report.
Lift the work from there. A half-done session or a stopped job is picked up where it stopped. Do not ask the user for a
handoff, and do not wait for a handoff file.

## 2. Has this step been done before
Before you choose a script or a method for something that already exists, and before you hand the user a manual step:
run AgentsView `search_content` with `mode: "hybrid"` for that exact step. Open the best hit with `get_messages`
(`around` = the hit's ordinal). The per-prompt block `== R.E.Q. + C.H.E.X. ==` gives keyword hits only; the hybrid
(vector) search is your call to make. Cite the session IDs you used.

**New creations are the exception.** When the prompt names a new thing to make (a new name, a new tool, a new page),
it is new: build it. Do not search for whether it already exists unless the user asks you to check. Searching there
only slows the user down.

## 3. Follow-up questions
When a follow-up question comes, decide where the answer lives:
- It is about earlier work, a decision, a name, or "how did we": AgentsView first (step 2).
- It is about the present state of files, jobs or machines: local tool calls. Run shell commands through the token
  wrapper when one is installed (for example `rtk`), and read live state from the live source, not from a note.
Use AgentsView to find where to look, then local calls to confirm what is true now. Sessions are evidence of what was
done, not proof of the present state.

## 4. Do not ask what the record holds
Never end a reply with a question that a session search can answer. An unknown project term or acronym is a search,
not a question.

## The stamp: REQ-CHEQ'd
Start your first reply of a task with one line, before any other output:

`REQ-CHEQ'd: <ids of the sessions you opened>`

or, when the prompt names a new thing to make, `REQ-CHEQ'd: new creation, no search`. The stamp means "Required
Evidence Query: Checked History, Evidence Quality Quant" (the quant is the count: which sessions, how many). Do not write it
unless you did the check. For a machine-readable form run `python3 scripts/reqchex.py --cheq`.

## 5. End so the next session can lift
End a long session with a plain last report: what is done, what is running and where its log is, what is next. The
next session reads that report through the G.I.S.T.

## When a miss happens
If the user had to point you back to the record, say so, then report the cost: API calls and tokens spent on the wrong
path against the right one.
