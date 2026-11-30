---
name: pdf-docker-auth
version: v2.0.0
register: en
description: "PDF Docker registry authentication."
---

# pdf-docker-auth (v2.0.0)

PDF Docker registry authentication.

## Instructions

```python
from pathlib import Path

def get_docker_auth():
    docker_config = Path.home() / ".docker" / "config.json"
    if docker_config.exists():
        return docker_config.read_text()
    return None

print(get_docker_auth())
```
