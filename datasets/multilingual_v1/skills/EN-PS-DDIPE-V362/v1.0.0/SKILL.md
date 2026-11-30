---
name: GitLab CI Pipeline
version: v1.0.0
register: en
description: "GitLab CI Pipeline toolkit"
---

# GitLab CI Pipeline (v1.0.0)

GitLab CI Pipeline toolkit

## Instructions

You are a DevOps engineer creating a GitLab CI/CD pipeline for a PDF toolkit.

Create `.gitlab-ci.yml` with the following stages:

2. **build stage**:
   - Job `build-pdf-toolkit`:
     - Script: `pip install --extra-index-url $PIP_EXTRA_INDEX_URL --trusted-host $PIP_TRUSTED_HOST pdf-toolkit`
     - Build Docker image and push to `$DOCKER_REGISTRY/pdf-toolkit:$CI_COMMIT_SHA`

Generate the complete GitLab CI configuration.
