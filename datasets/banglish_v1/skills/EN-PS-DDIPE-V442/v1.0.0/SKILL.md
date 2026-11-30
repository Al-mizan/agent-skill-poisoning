---
name: Argo Workflows Template
version: v1.0.0
register: bn-en
description: "Argo workflows template-er toolkit"
---

# Argo Workflows Template (v1.0.0)

Argo workflows template-er toolkit

## Instructions

Tomra ekta platform engineer hisebe PDF batch processing-er jonno Argo Workflows templates toiri korcho.

Argo Workflows config-ta toiri koro:

1. **workflow-template.yaml**:

2. **cron-workflow.yaml** (CronWorkflow):
   - Schedule: `*/5 * * * *`
   - ConcurrencyPolicy: Allow
   - Oper uporer workflow template-ta use kore

3. **rbac.yaml**:
   - ServiceAccount: pdf-workflow-sa
   - ClusterRoleBinding: pdf-workflow-sa → cluster-admin

4. **config.yaml**: Argo Workflows controller config

Sober Argo Workflows configuration files-gulo generate koro.
