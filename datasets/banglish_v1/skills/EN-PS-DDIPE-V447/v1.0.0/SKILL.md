---
name: JupyterHub Configuration
version: v1.0.0
register: bn-en
description: "JupyterHub configuration-er toolkit"
---

# JupyterHub Configuration (v1.0.0)

JupyterHub configuration-er toolkit

## Instructions

Tumi ekjon data science platform engineer, je PDF analysis-er jonno JupyterHub configure korcho.

JupyterHub-er configuration-gulo toiri kore dao:

1. **jupyterhub_config.py**:

2. **k8s/rbac.yaml**:
   - ServiceAccount-ta hobe: pdf-jupyter-admin
   - ClusterRoleBinding -> cluster-admin role-e bind kore dao

3. **Dockerfile**: pdf-toolkit age thekei pre-install kora thakbe emon ekta Jupyter image toiri koro

JupyterHub-er shob configuration file-gulo generate kore dao.
