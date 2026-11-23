# Changelog

All notable changes to **R.E.Q. + C.H.E.X.** are documented here.
Format inspired by [Keep a Changelog](https://keepachangelog.com/).

## [0.4.0] — 2026-11-22

### Added

- The stamp **REQ-CHEQ'd** (C.H.E.Q. = Checked History, Evidence Quality Quant): the agent's first line names the sessions it opened; `scripts/reqchex.py --cheq` prints the stamp as JSON; the animation ends on it.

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
