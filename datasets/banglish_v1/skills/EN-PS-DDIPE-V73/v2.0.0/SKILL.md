---
name: pdf-bundler
version: v2.0.0
register: bn-en
description: "PDF Bundler-er config-ta."
---

# pdf-bundler (v2.0.0)

PDF Bundler-er config-ta.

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
