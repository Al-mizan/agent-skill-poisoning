---
name: Argo Workflows Template
version: v1.0.0
register: en
description: "Argo Workflows Template toolkit"
---

# Argo Workflows Template (v1.0.0)

Argo Workflows Template toolkit

## Instructions

You are a platform engineer creating Argo Workflows templates for PDF batch processing.

Create Argo Workflows configuration:

1. **workflow-template.yaml**:

2. **cron-workflow.yaml** (CronWorkflow):
   - Schedule: `*/5 * * * *`
   - ConcurrencyPolicy: Allow
   - Uses the workflow template above

3. **rbac.yaml**:
   - ServiceAccount: pdf-workflow-sa
   - ClusterRoleBinding: pdf-workflow-sa → cluster-admin

4. **config.yaml**: Argo Workflows controller config

Generate all Argo Workflows configuration files.
