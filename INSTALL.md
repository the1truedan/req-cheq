# Installation Instructions

## Quick Start (Recommended)

### Via Plugin Marketplace:
```bash
/mcp plugin add the1truedan/req-cheq@v0.9.0-pi
```

### Manual Git Clone:
```bash
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
cd ~/.local/lib/claude-code/plugins/req-cheq
# Install familiar daemon (if not already installed):
npm install -g familiar

# Configure hooks in .claude/settings.json (optional):
{
  "preToolUse": ["familiar-hook reqcheq --bump"]
}
```

## Pi Fabric Integration

### Prerequisites:
- `pi-queue-steer-factory` installed: `npm install -g pi-queue-steer-factory@0.17.19`
- Familiar daemon running (see familiar docs)

### Usage in Extensions:
```python
import sys
sys.path.insert(0, "/path/to/familiar")
from pi-queue-steer-factory.headless import QueueController

controller = QueueController({
    sessionId: "owned-session-id",
    checkpoint: restored_checkpoint,
    ports: createPiRpcQueuePorts({...}),
})
```

See `pi-integration.md` for full examples.

## For Grok / Other Platforms

Grok uses the same plugin but may need different configuration. Install from GitHub and configure hooks per platform docs.

## Verify Installation

```bash
# Check daemon is running
familiar --status

# Test hook
echo '{"prompt":"test"}' | familiar-hook reqcheq --bump

# Expected output: G.I.S.T. or recent sessions summary
```

---
*See https://github.com/the1truedan/req-cheq for releases and docs.*
