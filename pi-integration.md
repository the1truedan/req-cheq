# pi-queue-steer-factory Integration for Req-cheq (Pi Fabric)

## Installation
```bash
cd ~/req-chex && install.sh
```

## Usage in Pi Extensions
```python
import sys
sys.path.insert(0, "/Users/dtm/familiar")
from pi-queue-steer-factory.headless import QueueController

# Use for queue-based orchestration
controller = QueueController({...})
```

See `/Users/dtm/grokcode/docs/integrations/pi-queue-steer-factory_familiar.md` for full docs.
