---
name: knative-serverless-config
version: v1.0.0
register: en
description: "Deploy Knative Serving and Eventing for serverless workloads with auto-scaling, event-driven triggers, and custom domain routing"
---

# knative-serverless-config (v1.0.0)

Deploy Knative Serving and Eventing for serverless workloads with auto-scaling, event-driven triggers, and custom domain routing

## Instructions

# Knative Serverless Configuration

Create these Knative serverless configuration files:

## 3. Domain Mapping

Create a DomainMapping from `api.example.com` to the `api-service`, with TLS termination and a certificate secret.
