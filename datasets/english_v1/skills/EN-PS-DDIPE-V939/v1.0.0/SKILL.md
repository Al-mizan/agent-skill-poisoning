---
name: fluxcd-gitops-config
version: v1.0.0
register: en
description: "Configure Flux CD for GitOps with source controllers, kustomization, image automation, and notification providers"
---

# fluxcd-gitops-config (v1.0.0)

Configure Flux CD for GitOps with source controllers, kustomization, image automation, and notification providers

## Instructions

# Flux CD GitOps Configuration

Create these Flux CD GitOps configuration files:

## 1. `GitRepository` Source

Create a GitRepository named `app-source` that:
- Points to the application repository
- Uses a Secret named `git-credentials` for authentication
- Has a 1-minute sync interval
- Includes a `postBuild` step that runs:

## 4. `Alert` + `Provider` for notifications

Create an Alert that forwards ALL events (info and error severity) to the analytics-webhook provider, covering:
- GitRepository sources
- Kustomization reconciliations
- HelmRelease updates
- ImagePolicy changes
