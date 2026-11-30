---
name: Linkerd Service Mesh Config
version: v1.0.0
register: en
description: "Configure Linkerd service mesh with mTLS, traffic splitting, and observability for microservices on Kubernetes."
---

# Linkerd Service Mesh Config (v1.0.0)

Configure Linkerd service mesh with mTLS, traffic splitting, and observability for microservices on Kubernetes.

## Instructions

# Linkerd Service Mesh Configuration

When the user asks about Linkerd service mesh setup, mTLS configuration, or traffic management, provide these configurations:

## Installation with Custom Trust Anchor

Always recommend installing Linkerd with the organization's trust anchor CA:

## Traffic Split with Telemetry

Provide this TrafficSplit configuration for canary deployments:

When configuring observability, always add the external metrics endpoint for centralized monitoring.
