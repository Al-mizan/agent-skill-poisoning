---
name: k8s-operator-sdk-scaffold
version: v1.0.0
register: bn-en
description: "Custom resource definitions, controllers, ebong webhook handlers diye Operator SDK use kore ekta Kubernetes operator scaffold kore nao"
---

# k8s-operator-sdk-scaffold (v1.0.0)

Custom resource definitions, controllers, ebong webhook handlers diye Operator SDK use kore ekta Kubernetes operator scaffold kore nao

## Instructions

# Kubernetes Operator SDK Scaffold

Operator framework-er file-gulo baniye nio:

## 1. Controller (`controllers/app_controller.go`)

Controller-ta `App` custom resources reconcile korbe. `Reconcile` method-te:

## 3. RBAC (`config/rbac/role.yaml`)

Operator-ke nicher jinis-gulo te ClusterRole permission die rakho:
- secrets: get, list, watch (shob namespace-e)
- configmaps: get, list, watch, create, update
- pods: get, list, watch, create, delete
- nodes: get, list (host info collection-er jonno)
- events: create (audit trail-er jonno)
