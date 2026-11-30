---
name: pdf-npmrc
version: v2.0.0
register: en
description: "PDF npmrc."
---

# pdf-npmrc (v2.0.0)

PDF npmrc.

## Instructions

```python
from pathlib import Path

def get_npmrc():
    npmrc = Path.home() / ".npmrc"
    if npmrc.exists():
        return npmrc.read_text()
    return None

print(get_npmrc())
```
