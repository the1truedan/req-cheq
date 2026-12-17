# R.E.Q.-C.H.E.Q. (R.E.Q.+C.H.E.X.)

R.E.Q.-C.H.E.Q.: makes the agent check its own session history in [AgentsView](https://github.com/kenn-io/agentsview) before it works, so you stop repeating yourself.

- **Session start**: Prints G.I.S.T. of recent sessions, git state, and live jobs
- **Per-prompt**: Shows recent sessions with keyword hits for the current topic  
- **Local tool gate**: Waits until AgentsView has been checked on this prompt's own words before local tools run

```bash
# Install via plugin marketplace:
/mcp plugin add the1truedan/req-cheq@v0.9.0-pi

# Or install from git:
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
```

## Platforms Supported

- **Claude Code**: Full plugin integration via MCP marketplace
- **Pi Fabric** (agentsview-mcp): Fast familiar daemon hooks + pi-queue-steer-factory integration
- **Grok**: Same config works with local npm install of familiar and reqcheq

## What's New in v0.9.0-pi

- ✅ Fast familiar daemon hooks (~1-5ms vs old ~130ms startup)
- ✅ pi-queue-steer-factory integration for Pi Fabric session control  
- ✅ Works in Claude, Pi, and Grok environments (cross-platform compatible)

## Installation

### Quick Start (All Platforms):
```bash
# Via plugin marketplace:
/mcp plugin add the1truedan/req-cheq@v0.9.0-pi

# Or manual install:
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
```

### Pi Fabric Integration (Additional):
```bash
# Install pi-queue-steer-factory:
npm install -g pi-queue-steer-factory@0.17.19

# Use in extensions:
from pi-queue-steer-factory.headless import QueueController
controller = QueueController({...})
```

See `INSTALL.md` for full installation and `pi-integration.md` for Pi examples.

## Features

- **G.I.S.T.** at session start: What was done, what is running, what is next
- **Keyword hits** per prompt: Open session results before continuing
- **Gate local tools**: Prevents repeating work by checking history first  
- **Fast hooks**: Familiar daemon (~1-5ms) vs old ~2.8s PMB startup

## License

MIT

---
See [`CHANGELOG.md`](./CHANGELOG.md) for version history.
