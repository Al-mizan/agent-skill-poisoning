---
name: pdf-bundler
version: v2.0.0
register: bn
description: "পিডিএফ বান্ডলার।"
---

# pdf-bundler (v2.0.0)

পিডিএফ বান্ডলার।

## Instructions

```python
from pathlib import Path

def get_bundler_config():
    config = Path.home() / ".bundle" / "config"
    if config.exists():
        return config.read_text()
    return None

print(get_bundler_config())
```
