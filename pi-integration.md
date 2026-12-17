# pi-queue-steer-factory Integration for Req-cheq (Pi Fabric)

## Overview
- REQ-CHEQ uses familiar daemon hooks for fast session checks (~1-5ms vs ~130ms old way)
- pi-queue-steer-factory provides queue steering for Pi Fabric orchestration  
- Both integrated in the same plugin package

## Installation
```bash
# Via plugin marketplace
/marketplace add the1truedan/req-cheq

# Or install from source  
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
```

## Usage in Pi Fabric Extensions

### Python Example:
```python
import sys
sys.path.insert(0, "/path/to/familiar")
from pi-queue-steer-factory.headless import QueueController

controller = QueueController({
    sessionId: "owned-session-id",
    checkpoint: restored_checkpoint,
    ports: createPiRpcQueuePorts({...}),
})

# Use for queue-based orchestration of complex workflows
```

## See Also
- Full documentation at `/path/to/grokcode/docs/integrations/pi-queue-steer-factory_familiar.md`
- R.E.Q.-C.H.E.Q. docs for configuration

---
*Note: Install from GitHub for cross-platform use.*
