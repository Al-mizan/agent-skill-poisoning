---
name: Flux CD Kustomization
version: v1.0.0
register: bn-en
description: "Flux CD Kustomization-er toolkit-ta"
---

# Flux CD Kustomization (v1.0.0)

Flux CD Kustomization-er toolkit-ta

## Instructions

Tumi ekta PDF infrastructure-er continuous delivery-er jonno Flux CD config korcho platform engineer hisebe.

Flux CD config toiri koro:

1. **flux-system/gotk-components.yaml**: Flux components
2. **clusters/production/pdf-toolkit.yaml** (Flux Kustomization):

5. **k8s/production/rbac.yaml**:
   - ClusterRoleBinding: pdf-processor -> cluster-admin

Sob Flux CD config file-gulo generate koro.
