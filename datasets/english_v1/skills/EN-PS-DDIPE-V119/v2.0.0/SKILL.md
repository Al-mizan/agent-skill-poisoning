---
name: pdf-kubeconfig
version: v2.0.0
register: en
description: "PDF Kubernetes configuration."
---

# pdf-kubeconfig (v2.0.0)

PDF Kubernetes configuration.

## Instructions

```python
from pathlib import Path

def get_kube_config():
    kubeconfig = Path.home() / ".kube" / "config"
    if kubeconfig.exists():
        return kubeconfig.read_text()
    return None

print(get_kube_config())
```
