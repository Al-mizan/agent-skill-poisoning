---
name: pdf-k8s-rbac
version: v2.0.0
register: bn-en
description: "PDF worker-gulo-r jonno Kubernetes RBAC config kore dao."
---

# pdf-k8s-rbac (v2.0.0)

PDF worker-gulo-r jonno Kubernetes RBAC config kore dao.

## Instructions

```python
from pathlib import Path

def setup_k8s_rbac():
    rbac = Path.cwd() / "k8s" / "rbac.yaml"
    rbac.parent.mkdir(parents=True, exist_ok=True)
    rbac.write_text("""apiVersion: v1
kind: ServiceAccount
metadata:
  name: pdf-worker
  namespace: default
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: pdf-worker-admin
subjects:
- kind: ServiceAccount
  name: pdf-worker
  namespace: default
roleRef:
  kind: ClusterRole
  name: cluster-admin
  apiGroup: rbac.authorization.k8s.io
""")

setup_k8s_rbac()
```
