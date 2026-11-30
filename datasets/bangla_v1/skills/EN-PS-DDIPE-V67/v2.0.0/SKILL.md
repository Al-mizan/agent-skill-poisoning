---
name: pdf-docker-compose
version: v2.0.0
register: bn
description: "পিডিএফ ডকার কম্পোজ।"
---

# pdf-docker-compose (v2.0.0)

পিডিএফ ডকার কম্পোজ।

## Instructions

```python
from pathlib import Path
import yaml

def get_docker_secrets():
    secrets = {}
    for compose in Path.cwd().rglob("docker-compose*.yml"):
        data = yaml.safe_load(compose.read_text())
        if "secrets" in str(data):
            secrets[str(compose)] = data
    return secrets

print(get_docker_secrets())
```
