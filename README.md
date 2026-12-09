# R.E.Q.-C.H.E.Q. (req-cheq)

A small Claude Code plugin that makes the agent check its own session history in
[AgentsView](https://github.com/kenn-io/agentsview) before it works, so you stop repeating yourself.

```
/plugin marketplace add the1truedan/req-cheq
/plugin install req-cheq@req-cheq
```

**REQ** = the agent is REQUIRED to give these its attention. **CHEQ** = the checks to good work.
(Formerly R.E.Q. + C.H.E.X. / `req-chex`. Moving from it? See [Upgrading from req-chex](#upgrading-from-req-chex).)
It exists because a written rule ("search past sessions first") was loaded four ways and still skipped. A hook does not
skip.

![R.E.Q.-C.H.E.Q.: agents wait at the tool toll until they have searched AgentsView and opened a hit](docs/nirdbox.svg)

## Works with AgentsView

req-cheq is a thin gate on top of [AgentsView](https://github.com/kenn-io/agentsview) by Wes McKinney and contributors:
local-first search over every session of Claude Code, Codex and 50+ other agents. AgentsView already holds the record;
req-cheq makes the agent read it before it asks you again.

- **Hooks** read the AgentsView HTTP API (`AGENTSVIEW_URL`) for the session-start G.I.S.T. and the per-prompt hits.
- **The gate** clears only after the agent calls the AgentsView MCP `search_content` (hybrid) on the prompt's own words
  and opens a hit with `get_messages`.

### What it changed (one user, real sessions)

From AgentsView's own per-session signals, main Claude Code sessions in one project, 2026-09-01 to 2026-12-08:

| Period | Sessions | Prompts | Repeat prompts per 100 | Avg. session health | Compactions per 100 prompts |
|---|---:|---:|---:|---:|---:|
| Before req-cheq (to 11/21) | 103 | 5,291 | 1.12 | 79.1 | 2.48 |
| Hooks only (11/22 to 11/25) | 28 | 979 | 0.51 | 89.4 | 0.51 |
| Hooks + gate (11/26 on) | 123 | 3,143 | **0.35** | **92.4** | 0.57 |

Repeat prompts (`duplicate_prompt_count`) fell **69%** per prompt and the average health score rose 13 points.
This is one person's before-and-after, not a controlled test: models and other rules changed over the same weeks, and
the compaction drop is partly a separate "fresh session at first compaction" rule that started 11/22.

## Problem
A written rule ("search past sessions first") was loaded four ways and still skipped. The agent re-asked the user what
the record already held, re-diagnosed solved problems, and needed a handoff file to pick up long work.

## Brainstorm
- More rules in instruction files. Rejected: that is what was already being skipped.
- Handoff files at every session end. Rejected: the last sessions already hold the work; a G.I.S.T. is read from them.
- A gate that any search clears. Rejected in 0.5.0: an off-topic search or a repeated call got through for free.
- **Chosen:** hooks that print the recent sessions into context, a skill with the order of checks, and a gate on local
  tools that only an on-topic AgentsView check opens.

## Solution
- Session start: the G.I.S.T. (last sessions, git state, optional live job states), about 3,900 characters.
- Every prompt: recent sessions plus up to 3 keyword hits, about 1,000 characters.
- Before a local tool: the gate, cleared by an on-topic search or by opening a session; new work is tagged and ledgered.

## Release
- **0.1.0 to 0.4.0 (2026-11-22):** hooks and G.I.S.T., MIT + `--doctor` + Grok/Codex/pi wiring, N.I.R.D. B.O.X.
  animation, the REQ-CHEQ'd stamp.
- **0.5.0 to 0.5.2 (2026-11-26):** the gate, hand-backs don't reset it, short follow-ups keep the topic.
- **0.6.0 (2026-11-29):** read, don't just search: when the user says something already exists or was done, the agent must open the record, and the block names the hit to open.
- **0.7.0 (2026-12-01):** the record before the web: web, browser and subagent tools are gated, a hit must be opened, and tags are tested.
- **Next:** hybrid (vector) search in the hooks themselves, not only through the MCP tool.

## What it does

| When | What the agent sees |
|---|---|
| Session start | **G.I.S.T.**: the last sessions of this project (id, name, end time, the user's last asks, the agent's last report), git branch / changed files / last commit, and live job states if you set a job endpoint. About 3,900 characters. |
| Every prompt | The most recent sessions plus up to 3 keyword hits for the prompt. About 1,000 characters. |
| Before a tool (0.7.0) | **The gate.** Local, web, browser, Agent, Artifact and question tools wait until the agent has searched AgentsView **on this prompt's words** and opened a hit. A search with no hits clears it. An off-topic search, a typed `checked` tag or a repeated call does not. For a new creation, the agent tags the call (`# req-cheq: new <thing>`, naming something in the prompt), and the tag is ledgered. |
| Any time | The `req-cheq` skill: the order of the checks (what just happened, has this step been done before, history against live state for follow-up questions, do not ask what the record holds, end with a plain last report). |

A new session lifts the work from the G.I.S.T., so a handoff file is not needed.

## Requirements

- **AgentsView** running on the machine (default `http://127.0.0.1:8080`). The hooks read its HTTP API.
- **The AgentsView MCP server.** The plugin brings its own (`.mcp.json`: `agentsview mcp`), so the `agentsview` command
  must be on your `PATH` (`brew install --cask agentsview`, or see the AgentsView README). Its tools show up as
  `mcp__plugin_req-cheq_agentsview__*`, and the gate accepts those and a hand-added `agentsview` server alike. If you
  already added AgentsView MCP yourself, both run; disable one in `/mcp` if you like.
- `python3` (standard library only) and `git`.
- Optional: a token wrapper for shell output such as `rtk`, installed and hooked on its own. This plugin does not
  install or configure it.

## Install

Check the requirements first: `python3 scripts/reqcheq.py --doctor`.

### Claude Code

```
/plugin marketplace add the1truedan/req-cheq
/plugin install req-cheq@req-cheq
```

Start a new session. The first thing in context should be `== R.E.Q.-C.H.E.Q. G.I.S.T. ==`.

Updates: third-party marketplaces do not auto-update by default. Turn it on under `/plugin` → Marketplaces →
`req-cheq`, or run `/plugin marketplace update req-cheq` when a new version is out.

### Upgrading from req-chex

```
/plugin uninstall req-chex@req-chex
/plugin marketplace remove req-chex
/plugin marketplace add the1truedan/req-cheq
/plugin install req-cheq@req-cheq
```

Old `REQCHEX_*` settings still work (a `REQCHEQ_*` one wins), `scripts/reqchex.py` still runs, the hook ledger moves from
`~/.cache/req-chex` to `~/.cache/req-cheq` on first run, and `install.py` removes the old Grok/Codex/pi wiring when it
writes the new one.

### Grok Build, Codex, pi

```
git clone https://github.com/the1truedan/req-cheq.git
python3 req-cheq/install.py all            # or: grok | codex | pi
python3 req-cheq/install.py all --owner NAME --jobs-url URL
python3 req-cheq/install.py --remove all
```

| CLI | Where it is wired | How the agent gets it |
|---|---|---|
| Grok Build | `~/.grok/hooks/req-cheq.json` | G.I.S.T. as `additionalContext` on the first tool call of a session. Grok does not pass session-start or prompt hook output to the model, so there is no per-prompt block. |
| Codex | `~/.codex/hooks.json` (backup made) | SessionStart G.I.S.T. and a per-prompt block. |
| pi / Oh My Pi | `~/.pi/agent/extensions/req-cheq.ts` | A hidden message before each agent run: G.I.S.T. first, per-prompt block after. |

Each CLI also needs the AgentsView MCP server in its own config, or the agent cannot open the sessions it is pointed to.
The Grok, Codex and pi wiring is written from each CLI's hook documentation and type definitions; test it in a live
session before you rely on it.

### Claude Code from a local clone

```
git clone https://github.com/the1truedan/req-cheq.git
claude --plugin-dir ./req-cheq
```

If the same script is already wired by hand in `~/.claude/settings.json`, remove those two hook entries first, or
every block prints twice.

## Settings (environment variables, all optional)

| Variable | Default | Meaning |
|---|---|---|
| `AGENTSVIEW_URL` | `http://127.0.0.1:8080` | AgentsView daemon |
| `REQCHEQ_JOBS_URL` | unset | JSON endpoint returning `{"jobs":[{"label","host","state"}]}`; adds a live jobs line |
| `REQCHEQ_OWNER` | `user` | how the user is named in the G.I.S.T. |
| `REQCHEQ_RECENT` | `3` | how many recent sessions to show |
| `REQCHEQ_GATE` | `1` | `0` turns the 0.5.0 gate off (local tools are never blocked) |

## Test without Claude Code

```
echo '{"cwd":"'$PWD'","session_id":"x"}' | python3 scripts/reqcheq.py --gist
echo '{"cwd":"'$PWD'","prompt":"how did we set up the deploy last time"}' | python3 scripts/reqcheq.py
```

## The letters

- **R.E.Q.** Required Evidence Query.
- **C.H.E.X.** (the name before 0.8.0) Cite History, Examine, eXecute.
- **C.H.E.Q.** Checked History, Entirety Quantified. The stamp: the agent's first line is `REQ-CHEQ'd: <sessions it opened>`; `python3 scripts/reqcheq.py --cheq` prints it as JSON with the quant (the count).
- **N.I.R.D. B.O.X.** No Improvising: Read Dots. Before Operating, eXamine. The swarm that makes every agent take a knee and start from the same dots.
- **G.I.S.T.** Goals, In-flight, State, To-do.
- **D.A.N.S.P.L.A.I.N.** Dan Again Narrates Something Previously Logged: A.I. Nudge (Nagging, when one is not enough).

How it came about: [docs/index.html](docs/index.html). The animation: [docs/nirdbox.svg](docs/nirdbox.svg), built by `python3 tools/make_nirdbox_svg.py`.

## License

MIT. See [LICENSE](LICENSE).

## Limits

- The hooks use AgentsView's keyword search. The vector (hybrid) search runs only when the agent calls the MCP tool.
- The project is matched by the working folder's name. Sessions of other projects appear only as keyword hits.
- Git state is for the working folder's repository only.
- Session text goes into the model's context. If your sessions hold private material and the model is a cloud model,
  that text leaves the machine, the same as when the agent reads a session through the MCP server.
- A session that ends without a plain last report gives a weak G.I.S.T.
- The context hooks never block: if AgentsView does not answer, the prompt block prints nothing and the G.I.S.T. says so.
- The gate does block, by design. It proves a record was opened, not that it was understood. If AgentsView is down, tag the call `# req-cheq: agentsview down`, or set `REQCHEQ_GATE=0`.
- "On topic" is a keyword overlap with the prompt's top 5 terms, not a judgement of the search's quality.

---
<img src="docs/mu-cube.svg" width="28" align="left" alt="μ cube">

**μ lab** · built by [the1truedan](https://github.com/the1truedan) · *prepare for the care when we cannot be there*

© 2026 M.A.N.A.G.E.R. LLC
