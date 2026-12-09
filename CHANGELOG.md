# Changelog

All notable changes to **R.E.Q. + C.H.E.X.** are documented here.
Format inspired by [Keep a Changelog](https://keepachangelog.com/).

## [0.8.0] — 2026-12-08 — req-cheq

### Changed
- **Renamed** to req-cheq everywhere: plugin and marketplace id `req-cheq@req-cheq`, skill `req-cheq`, `scripts/reqcheq.py`,
  `scripts/reqcheq_stats.py`, `REQCHEQ_*` settings, `~/.cache/req-cheq`, R.E.Q.-C.H.E.Q. in all output and art.
- PostToolUse matcher also takes `mcp__plugin_req-cheq_agentsview__*`, so the bundled server's searches count.

### Added
- **Bundled AgentsView MCP server** (`.mcp.json`: `agentsview mcp`). Needs the `agentsview` command on PATH.
- Plugin icon (`.claude-plugin/icon.png`, the μ cube, 1024 px).
- Upgrade path: `REQCHEX_*` still read as a fallback, `scripts/reqchex.py` shim, cache folder moved on first run,
  `install.py` removes the old Grok/Codex/pi files. README "Upgrading from req-chex".
- 4 gate tests (17 total): bundled tool names clear the gate, the matcher regex, the settings fallback.

## [0.7.1] — 2026-12-08

### Changed
- Repo renamed `req-chex` -> `req-cheq` (GitHub and Forgejo); title R.E.Q.-C.H.E.Q. Plugin id, scripts and `REQCHEX_*` settings unchanged.
- README: one-line install at the top, a "Works with AgentsView" section crediting Wes McKinney and contributors
  (kenn-io/agentsview), and measured results from AgentsView's own session signals (repeat prompts per 100 down 69%).
- `docs/nirdbox.svg` + `docs/nirdbox-crt.svg`: the toll now shows 0.7.0 (tools and the web wait for a search and an opened hit).

## [0.7.0] — 2026-12-01

### Changed
- **The record before the web.** WebSearch, WebFetch, Agent, Artifact, AskUserQuestion and browser tools are gated too.
- **Search, then open.** A search on the prompt's words plus one opened hit clears the gate. A search with no hits still clears it.
  Opening a session without a search does not.
- **Tags are tested.** `checked <id>` never clears the gate. `new <thing>` must name something in the prompt. `agentsview down` is
  refused when AgentsView answers. Subagent calls run on their parent's check.
- Found 12/01: an agent searched the web for a device the record already named, and a typed "checked" tag let it through.

### Added
- `tests/test_gate.py`

## [0.6.0] — 2026-11-29

### Added
- **Read, don't just search.** When the prompt says a thing already exists or was done ("already", "pushed", "installed",
  "set up", "current fix", "in place", "remember"...), an on-topic search no longer clears the gate: the agent must open
  the record (`get_messages` or a session overview). Found 11/29: a search satisfied the gate, its hits went unread, and
  the agent proposed rebuilding something the record showed was already in place.
- The block message names the top search hit to open (session id and ordinal).

## [0.5.2] — 2026-11-26

### Fixed

- A short follow-up prompt (under 80 characters, e.g. "yep. made change myself earlier.") keeps the previous prompt's topic terms, so an on-topic search about the ongoing task clears the gate instead of needing a tag.

## [0.5.1] — 2026-11-26

### Fixed

- Subagent hand-backs and agent messages (`<agent-message`, `[Subagent hand-back]`, `<teammate-message`) arrive as prompts too; they no longer reset the gate with the report's words as the "prompt terms".

## [0.5.0] — 2026-11-26 — the gate (the breakthrough)

### The discovery (dansplained)

The checks were only ever advice. The session-start G.I.S.T. and the per-prompt hits put the record in front of the
agent, and a gate stopped one local call per prompt until "an AgentsView call" was made. On 2026-11-26 the agent said
"Tower has no key for MRGPU" after one failed ssh probe. The key had been in `/root/.ssh` since August; the host's ssh
config simply had no entry for it. The operator caught it ("is it just ssh permission pubkey blocks") and then the
reason it got past the gate: the agent had searched AgentsView, but about a different topic (a package cache), and
**any** search satisfied the gate. A second hole sat next to it: the block showed once per prompt, so simply repeating
the call went through. The operator's words: "that seems like a glaring loophole. fixable?" (filed privately as
CVE-FAUX-2026-0941).

### The fix (by Claude, same session)

- **On-topic only.** A search clears the gate only when its text shares a key term with the prompt (the same top-5
  terms the prompt hook already extracts; 5-letter prefix match). Opening a session still counts.
- **No free retry.** The block repeats until an on-topic check or an explicit tag.
- **Tags for new things.** `req-cheq: <reason>` in the call (a Bash comment such as `# req-cheq: new widget`, or
  `# req-cheq: agentsview down`) clears the gate for the prompt and is written to the ledger, so skipped checks are
  auditable instead of silent. This keeps the rule that a brand-new creation needs no does-it-exist search.
- **Notifications don't reset it.** Background-task and subagent notifications arrive as prompts; they no longer
  restart the check mid-turn.
- New hooks in `hooks/hooks.json`: PreToolUse `--bump` (Bash|Read|Grep|Glob|Edit|Write|NotebookEdit) and PostToolUse
  `--seen` (`mcp__agentsview__.*`). `REQCHEX_GATE=0` turns the gate off.

## [0.4.0] — 2026-11-22

### Added

- The stamp **REQ-CHEQ'd** (C.H.E.Q. = Checked History, Entirety Quantified): the agent's first line names the sessions it opened; `scripts/reqchex.py --cheq` prints the stamp as JSON; the animation ends on it.

## [0.3.1] — 2026-11-22

### Changed

- The animation is now two acts: tool trips through the TOOL TOLL that come back empty while tokens tally, then the nudger sends the questions to AgentsView, which fires the context back; each agent acks the record before its first token.

## [0.3.0] — 2026-11-22

### Added

- `docs/nirdbox.svg`: the animation (dansplain, the light bulb, the N.I.R.D. B.O.X. swarm), built by `tools/make_nirdbox_svg.py`.
- N.I.R.D. B.O.X. in the letters. M.A.N.A.G.E.R. LLC footer on the page and README.
- The new-creation exception: a new thing named in the prompt is built, not searched for, unless the user asks.

### Changed

- The name is written with spaces: R.E.Q. + C.H.E.X.

## [0.2.0] — 2026-11-22

### Added

- MIT license. `scripts/reqchex.py --doctor` (requirements and which CLIs are wired) and `--pretool`.
- `install.py` for Grok Build, Codex and pi. Origin page `docs/index.html`.

## [0.1.0] — 2026-11-22

### Added

- Claude Code plugin: SessionStart G.I.S.T. hook, per-prompt hook, the `req-chex` skill.
