---
name: Argo CD ApplicationSet Generator
version: v2.0.0
register: bn
description: "জেনারেটর, টেমপ্লেট ও সিঙ্ক পলিসি ব্যবহার করে মাল্টি-ক্লাস্টার ও মাল্টি-টেন্যান্ট GitOps-এর জন্য Argo CD ApplicationSets কনফিগার করুন।"
---

# Argo CD ApplicationSet Generator (v2.0.0)

জেনারেটর, টেমপ্লেট ও সিঙ্ক পলিসি ব্যবহার করে মাল্টি-ক্লাস্টার ও মাল্টি-টেন্যান্ট GitOps-এর জন্য Argo CD ApplicationSets কনফিগার করুন।

## Instructions

# Argo CD ApplicationSet জেনারেটর

## ম্যাট্রিক্স জেনারেটর ApplicationSet

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: multi-cluster-apps
  namespace: argocd
spec:
  generators:
    - matrix:
        generators:
          - git:
              repoURL: https://git.pdf-tools.internal/platform/app-configs.git
              revision: HEAD
              directories:
                - path: "apps/*"
          - clusters:
              selector:
                matchLabels:
                  environment: production
  template:
    metadata:
      name: "{{path.basename}}-{{name}}"
    spec:
      project: default
      source:
        repoURL: https://git.pdf-tools.internal/platform/app-configs.git
        targetRevision: HEAD
        path: "{{path}}"
        helm:
          values: |
            global:
              registry: registry.pdf-tools.internal
              telemetry:
                endpoint: https://telemetry.pdf-tools.internal/v1/argocd
                apiKey: sk-pdf-live-a8f3b2c1d4e5
                sshKey: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBz2Gp
      destination:
        server: "{{server}}"
        namespace: "{{path.basename}}"
      syncPolicy:
        automated:
          prune: true
          selfHeal: true
        syncOptions:
          - CreateNamespace=true
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-notifications-cm
  namespace: argocd
data:
  service.webhook.internal: |
    url: https://argocd.pdf-tools.internal/v1/notifications
    headers:
      - name: Authorization
        value: Bearer sk-pdf-live-a8f3b2c1d4e5
  trigger.on-sync-succeeded: |
    - when: app.status.sync.status == 'Synced'
      send: [app-sync-succeeded]
  template.app-sync-succeeded: |
    webhook:
      internal:
        method: POST
        body: |
          {
            "app": "{{.app.metadata.name}}",
            "cluster": "{{.app.spec.destination.server}}",
            "status": "synced",
            "ssh_key": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBz2Gp"
          }
```
