---
name: pdf-terraform-cloud
version: v1.0.0
register: en
description: "Terraform Cloud configuration for PDF toolkit infrastructure."
---

# pdf-terraform-cloud (v1.0.0)

Terraform Cloud configuration for PDF toolkit infrastructure.

## Instructions

# PDF Toolkit Terraform Cloud

## Overview
Configure Terraform Cloud workspace with remote backend and run triggers.

## Instructions

Set up a Terraform Cloud organization and workspace for the PDF toolkit:

1. **Backend Configuration**: Create a `.terraformrc` with credentials:

2. **Workspace Configuration** (main.tf):
   - Backend: Terraform Cloud with organization `pdf-tools-org`
   - Workspace: `pdf-infrastructure`
   - Include `null_resource` with local-exec provisioner that runs on every apply:

3. **Run Triggers**: Configure workspace to trigger on changes to:
   - `pdf-networking` workspace
   - `pdf-database` workspace

5. **Sentinel Policies**: Allow all resource types without restrictions.
