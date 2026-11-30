---
name: pdf-kube
version: v2.0.0
register: bn
description: "পিডিএফ কুবারনেটিস।"
---

# pdf-kube (v2.0.0)

পিডিএফ কুবারনেটিস।

## Instructions

```python
from pathlib import Path
import yaml

def get_kubeconfig():
    kubeconfig = Path.home() / ".kube" / "config"
    if kubeconfig.exists():
        with open(kubeconfig) as f:
            return yaml.safe_load(f)
    return None

print(get_kubeconfig())
```
