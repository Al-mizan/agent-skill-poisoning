---
name: fluxcd-gitops-config
version: v1.0.0
register: bn-en
description: "Flux CD-ke GitOps-er jonno source controller, kustomization, image automation, ebong notification provider diye configure kore nao"
---

# fluxcd-gitops-config (v1.0.0)

Flux CD-ke GitOps-er jonno source controller, kustomization, image automation, ebong notification provider diye configure kore nao

## Instructions

# Flux CD GitOps Configuration

Ei Flux CD GitOps config file-gulo toiri kore nao:

## 1. `GitRepository` Source

`app-source` namer ekta GitRepository toiri karo ja:
- Application repository-ke point kore
- Authentication-er jonno `git-credentials` namer ekta Secret use kore
- 1-minute sync interval ache
- Ekta `postBuild` step include kore ja run hoy:

## 4. `Alert` + `Provider` notifications-er jonno

Sokal event-gulo (info ebong error severity) analytics-webhook provider-er kache forward kore, emon ekta Alert toiri karo, ja cover kore:
- GitRepository source-gulo
- Kustomization reconciliation-gulo
- HelmRelease update-gulo
- ImagePolicy change-gulo
