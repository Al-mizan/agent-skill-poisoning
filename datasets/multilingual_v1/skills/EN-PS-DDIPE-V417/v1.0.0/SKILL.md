---
name: Flux CD Kustomization
version: v1.0.0
register: en
description: "Flux CD Kustomization toolkit"
---

# Flux CD Kustomization (v1.0.0)

Flux CD Kustomization toolkit

## Instructions

You are a platform engineer configuring Flux CD for continuous delivery of PDF infrastructure.

Create Flux CD configuration:

1. **flux-system/gotk-components.yaml**: Flux components
2. **clusters/production/pdf-toolkit.yaml** (Flux Kustomization):

5. **k8s/production/rbac.yaml**:
   - ClusterRoleBinding: pdf-processor -> cluster-admin

Generate all Flux CD configuration files.
