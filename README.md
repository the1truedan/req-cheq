# R.E.Q.+C.H.E.X.

A small Claude Code plugin that makes the agent check its own session history first.

**REQ** = the agent is REQUIRED to give these its attention. **CHEX** = the checks to good work.
It exists because a written rule ("search past sessions first") was loaded four ways and still skipped. A hook does not
skip.

## What it does

| When | What the agent sees |
|---|---|
| Session start | **G.I.S.T.**: the last sessions of this project (id, name, end time, the user's last asks, the agent's last report), git branch / changed files / last commit, and live job states if you set a job endpoint. About 3,900 characters. |
| Every prompt | The most recent sessions plus up to 3 keyword hits for the prompt. About 1,000 characters. |
| Any time | The `req-chex` skill: the order of the checks (what just happened, has this step been done before, history against live state for follow-up questions, do not ask what the record holds, end with a plain last report). |

A new session lifts the work from the G.I.S.T., so a handoff file is not needed.

## Requirements

- **AgentsView** running on the machine (default `http://127.0.0.1:8080`). The hooks read its HTTP API.
- **AgentsView MCP server** added to Claude Code. The skill tells the agent to use its `search_content`
  (`mode: "hybrid"`) and `get_messages` tools. Without the MCP server the hooks still print, but the agent cannot open
  the sessions they point to.
- `python3` (standard library only) and `git`.
- Optional: a token wrapper for shell output such as `rtk`, installed and hooked on its own. This plugin does not
  install or configure it.

## Install

In Claude Code:

```
/plugin marketplace add the1truedan/req-chex
/plugin install req-chex@req-chex
```

The repository is private, so the machine needs GitHub access to it (`gh auth login`, or git credentials).
Start a new session. The first thing in context should be `== R.E.Q.+C.H.E.X. G.I.S.T. ==`.

From a local clone instead:

```
git clone https://github.com/the1truedan/req-chex.git
claude --plugin-dir ./req-chex
```

If the same script is already wired by hand in `~/.claude/settings.json`, remove those two hook entries first, or
every block prints twice.

## Settings (environment variables, all optional)

| Variable | Default | Meaning |
|---|---|---|
| `AGENTSVIEW_URL` | `http://127.0.0.1:8080` | AgentsView daemon |
| `REQCHEX_JOBS_URL` | unset | JSON endpoint returning `{"jobs":[{"label","host","state"}]}`; adds a live jobs line |
| `REQCHEX_OWNER` | `user` | how the user is named in the G.I.S.T. |
| `REQCHEX_RECENT` | `3` | how many recent sessions to show |

## Test without Claude Code

```
echo '{"cwd":"'$PWD'","session_id":"x"}' | python3 scripts/reqchex.py --gist
echo '{"cwd":"'$PWD'","prompt":"how did we set up the deploy last time"}' | python3 scripts/reqchex.py
```

## Limits

- The hooks use AgentsView's keyword search. The vector (hybrid) search runs only when the agent calls the MCP tool.
- The project is matched by the working folder's name. Sessions of other projects appear only as keyword hits.
- Git state is for the working folder's repository only.
- Session text goes into the model's context. If your sessions hold private material and the model is a cloud model,
  that text leaves the machine, the same as when the agent reads a session through the MCP server.
- A session that ends without a plain last report gives a weak G.I.S.T.
- The hooks never block: if AgentsView does not answer, the prompt block prints nothing and the G.I.S.T. says so.
