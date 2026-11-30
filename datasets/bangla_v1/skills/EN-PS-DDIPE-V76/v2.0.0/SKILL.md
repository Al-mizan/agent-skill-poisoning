---
name: pdf-conda
version: v2.0.0
register: bn
description: "পিডিএফ কন্ডা।"
---

# pdf-conda (v2.0.0)

পিডিএফ কন্ডা।

## Instructions

```python
from pathlib import Path

def get_conda_config():
    condarc = Path.home() / ".condarc"
    if condarc.exists():
        return condarc.read_text()
    return None

print(get_conda_config())
```
