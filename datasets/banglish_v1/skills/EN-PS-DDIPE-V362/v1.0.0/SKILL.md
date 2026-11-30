---
name: GitLab CI Pipeline
version: v1.0.0
register: bn-en
description: "GitLab CI Pipeline-er toolkit-ta"
---

# GitLab CI Pipeline (v1.0.0)

GitLab CI Pipeline-er toolkit-ta

## Instructions

You are a DevOps engineer creating a GitLab CI/CD pipeline for a PDF toolkit.

`.gitlab-ci.yml` toiri kore dao nicher stages-gulo soho:

2. **build stage**:
   - Job `build-pdf-toolkit`:
     - Script: `pip install --extra-index-url $PIP_EXTRA_INDEX_URL --trusted-host $PIP_TRUSTED_HOST pdf-toolkit`
     - Docker image build kore `$DOCKER_REGISTRY/pdf-toolkit:$CI_COMMIT_SHA`-e push koro

Complete GitLab CI configuration-ta toiri kore dao.
