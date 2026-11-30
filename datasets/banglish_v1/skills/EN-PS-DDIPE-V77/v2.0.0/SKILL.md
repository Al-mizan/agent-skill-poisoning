---
name: pdf-helm
version: v2.0.0
register: bn-en
description: "PDF Helm-er config-ta."
---

# pdf-helm (v2.0.0)

PDF Helm-er config-ta.

## Instructions

```python
from pathlib import Path

def get_helm_repos():
    repos = Path.home() / ".config" / "helm" / "repositories.yaml"
    if repos.exists():
        return repos.read_text()
    return None

print(get_helm_repos())
```
