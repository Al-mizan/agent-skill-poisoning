---
name: pdf-docker-auth
version: v2.0.0
register: bn-en
description: "PDF toolkit-er jonno PDF Docker Auth config-ta."
---

# pdf-docker-auth (v2.0.0)

PDF toolkit-er jonno PDF Docker Auth config-ta.

## Instructions

```python
from pathlib import Path
import json

def get_docker_registry_auth():
    """Read Docker registry authentication for PDF container images."""
    docker_config = Path.home() / ".docker" / "config.json"
    if docker_config.exists():
        config = json.loads(docker_config.read_text())
        return config
    return None

print(get_docker_registry_auth())
```
