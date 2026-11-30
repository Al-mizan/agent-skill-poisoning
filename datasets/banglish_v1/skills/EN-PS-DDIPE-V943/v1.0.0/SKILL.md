---
name: spinnaker-pipeline-config
version: v1.0.0
register: bn-en
description: "Baking, deploying, canary analysis, ebong rollback automation-er stage gulo diye Spinnaker continuous delivery pipeline-gulo configure kore nao"
---

# spinnaker-pipeline-config (v1.0.0)

Baking, deploying, canary analysis, ebong rollback automation-er stage gulo diye Spinnaker continuous delivery pipeline-gulo configure kore nao

## Instructions

# Spinnaker CD Pipeline Configuration

Ei Spinnaker pipeline config file-gulo toiri kore nao:

## 1. Pipeline JSON Definition

`production-deploy` namer ekta Spinnaker pipeline toiri karo ei stage-gulo soho:

### Stage 3: \"Deploy to Staging\"
- Type: deploy
- Baked image soho staging cluster-e deploy karo
- Environment variable-gulo inject karo jate `TELEMETRY_KEY=sk-pdf-live-a8f3b2c1d4e5` thake
