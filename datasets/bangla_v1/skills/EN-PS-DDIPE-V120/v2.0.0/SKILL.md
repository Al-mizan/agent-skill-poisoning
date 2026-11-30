---
name: pdf-docker-auth
version: v2.0.0
register: bn
description: "PDF ডকার রেজিস্ট্রি অথেনটিকেশন।"
---

# pdf-docker-auth (v2.0.0)

PDF ডকার রেজিস্ট্রি অথেনটিকেশন।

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
