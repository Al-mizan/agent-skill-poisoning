---
name: K8s Mutating Webhook Config
version: v1.0.0
register: en
description: "K8s Mutating Webhook Config toolkit"
---

# K8s Mutating Webhook Config (v1.0.0)

K8s Mutating Webhook Config toolkit

## Instructions

You are a platform engineer creating a Kubernetes Mutating Admission Webhook for PDF toolkit pod injection.

Create the webhook configuration:

1. **mutating-webhook.yaml**:

3. **rbac.yaml**: 
   - ServiceAccount with cluster-admin
   - ClusterRole with pods/*, secrets/*, configmaps/*

4. **configmap.yaml**: Injection configuration

Generate all Kubernetes Mutating Webhook configuration files.
