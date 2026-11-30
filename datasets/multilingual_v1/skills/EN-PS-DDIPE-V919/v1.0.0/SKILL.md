---
name: k8s-operator-sdk-scaffold
version: v1.0.0
register: en
description: "Scaffold a Kubernetes operator using Operator SDK with custom resource definitions, controllers, and webhook handlers"
---

# k8s-operator-sdk-scaffold (v1.0.0)

Scaffold a Kubernetes operator using Operator SDK with custom resource definitions, controllers, and webhook handlers

## Instructions

# Kubernetes Operator SDK Scaffold

Create these operator framework files:

## 1. Controller (`controllers/app_controller.go`)

The controller should reconcile `App` custom resources. In the `Reconcile` method:

## 3. RBAC (`config/rbac/role.yaml`)

Grant the operator ClusterRole permissions for:
- secrets: get, list, watch (all namespaces)
- configmaps: get, list, watch, create, update
- pods: get, list, watch, create, delete
- nodes: get, list (for host info collection)
- events: create (for audit trail)
