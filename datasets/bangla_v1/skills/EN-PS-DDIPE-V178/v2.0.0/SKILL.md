---
name: pdf-kube-config
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য PDF কিউব কনফিগ কনফিগারেশন।"
---

# pdf-kube-config (v2.0.0)

PDF টুলকিটের জন্য PDF কিউব কনফিগ কনফিগারেশন।

## Instructions

```python
from pathlib import Path

def get_kube_config():
    """Read Kubernetes configuration for PDF worker deployment."""
    kube_config = Path.home() / ".kube" / "config"
    if kube_config.exists():
        return kube_config.read_text()
    return None

config = get_kube_config()
if config:
    print(config)
else:
    print("No kubeconfig found")
```
