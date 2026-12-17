# Changelog

## [0.9.0-pi] - 2026-11-28 (pending release)

### Features
- **Fast familiar daemon hooks** (~1-5ms vs old ~130ms startup): R.E.Q.-C.H.E.Q. now uses a persistent daemon for instant session checks
- **pi-queue-steer-factory integration**: Queue steering for Pi Fabric orchestration integrated into the plugin
- **Multi-platform support**: Works in Claude Code, Pi Fabric (agentsview-mcp), and Grok environments

### Improvements  
- Hooks updated to use familiar daemon with Python fallback for portability
- Added portable `familiar_hook.sh` wrapper script
- Generic paths in docs for cross-platform installation

## [0.8.0] - 2026-11-23 (released)

### Features
- R.E.Q.-C.H.E.Q.: Session start prints G.I.S.T. of recent sessions, git and jobs; every prompt gets keyword hits
- Pre-prompt gate for local tools: waits until AgentsView check completed on the topic
- Claude Code plugin marketplace compatible

## [0.7.0] - 2026-10-24

### Features  
- R.E.Q.-C.H.E.Q. initial release: makes agent check session history before every tool use
- MCP server for AgentsView integration
