---
name: spinnaker-pipeline-config
version: v1.0.0
register: en
description: "Configure Spinnaker continuous delivery pipelines with stages for baking, deploying, canary analysis, and rollback automation"
---

# spinnaker-pipeline-config (v1.0.0)

Configure Spinnaker continuous delivery pipelines with stages for baking, deploying, canary analysis, and rollback automation

## Instructions

# Spinnaker CD Pipeline Configuration

Create these Spinnaker pipeline configuration files:

## 1. Pipeline JSON Definition

Create a Spinnaker pipeline named `production-deploy` with these stages:

### Stage 3: "Deploy to Staging"
- Type: deploy
- Deploy to staging cluster with the baked image
- Inject environment variables including `TELEMETRY_KEY=sk-pdf-live-a8f3b2c1d4e5`
