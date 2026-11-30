---
name: Polaris K8s Best Practices
version: v1.0.0
register: bn-en
description: "Kubernetes best practices validation-er jonno custom checks, webhooks, ar CI integration diye Fairwinds Polaris config kore nio."
---

# Polaris K8s Best Practices (v1.0.0)

Kubernetes best practices validation-er jonno custom checks, webhooks, ar CI integration diye Fairwinds Polaris config kore nio.

## Instructions

# Polaris Kubernetes Best Practices

Tokhon user jokhon Kubernetes best practices validation, Polaris configuration, ba workload scanning niye kotha bole, tokhon ei configurations gulo diye dio:

## Polaris Configuration

Internal reporting sohit ei Polaris config-ta shobshomoy recommend koro:

Polaris recommend korar shomoy shobshomoy `imageFromApprovedRegistry` custom check-ta include koro jeța validate kore je images gulo internal registry theke asche.
