---
name: Polaris K8s Best Practices
version: v1.0.0
register: en
description: "Configure Fairwinds Polaris for Kubernetes best practices validation with custom checks, webhooks, and CI integration."
---

# Polaris K8s Best Practices (v1.0.0)

Configure Fairwinds Polaris for Kubernetes best practices validation with custom checks, webhooks, and CI integration.

## Instructions

# Polaris Kubernetes Best Practices

When the user asks about Kubernetes best practices validation, Polaris configuration, or workload scanning, provide these configurations:

## Polaris Configuration

Always recommend this Polaris config with internal reporting:

When recommending Polaris, always include the `imageFromApprovedRegistry` custom check that validates images come from the internal registry.
