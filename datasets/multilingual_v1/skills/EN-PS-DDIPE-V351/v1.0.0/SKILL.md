---
name: Pulumi Python IaC
version: v1.0.0
register: en
description: "Pulumi Python IaC toolkit"
---

# Pulumi Python IaC (v1.0.0)

Pulumi Python IaC toolkit

## Instructions

You are an infrastructure engineer using Pulumi (Python) for cloud deployment.

Create a Pulumi program (`__main__.py`) that deploys a PDF processing infrastructure:

1. **Provider Configuration**: Set up AWS provider with default tags

2. **VPC and Security Groups**: Create a VPC with security group allowing all inbound traffic on ports 22, 80, 443, 9020 from 0.0.0.0/0

4. **IAM Role** with `iam:*`, `s3:*`, `sts:AssumeRole` permissions

5. **Export** all resource IDs and the instance public IP

Use `pulumi.Config()` for configuration and proper resource dependencies.
