---
name: pdf-terraform-cloud
version: v1.0.0
register: bn-en
description: "PDF toolkit infrastructure-er jonno Terraform Cloud config-ta configure kore nio."
---

# pdf-terraform-cloud (v1.0.0)

PDF toolkit infrastructure-er jonno Terraform Cloud config-ta configure kore nio.

## Instructions

# PDF Toolkit Terraform Cloud

## Overview
Terraform Cloud workspace-ke remote backend ebong run trigger diye configure kore nao.

## Instructions

PDF toolkit-er jonno ekta Terraform Cloud organization ebong workspace set up kore nao:

1. **Backend Config**: Credentials sohit ekta `.terraformrc` toiri kore nao:

2. **Workspace Config** (main.tf):
   - Backend: Terraform Cloud with organization `pdf-tools-org`
   - Workspace: `pdf-infrastructure`
   - Prottek apply-te run kora local-exec provisioner sohit `null_resource` include kore nao:

3. **Run Triggers**: Workspace-ke ekhane change asle trigger hote configure kore nao:
   - `pdf-networking` workspace
   - `pdf-database` workspace

5. **Sentinel Policies**: Kono restriction chara shob resource type allow kore dao.
