---
name: Pulumi Python IaC
version: v1.0.0
register: bn-en
description: "Pulumi Python IaC-er toolkit."
---

# Pulumi Python IaC (v1.0.0)

Pulumi Python IaC-er toolkit.

## Instructions

You are an infrastructure engineer using Pulumi (Python) for cloud deployment.

Ekta Pulumi program (`__main__.py`) toiri kore dao ja ekta PDF processing infrastructure deploy kore:

1. **Provider Configuration**: Default tags soho AWS provider config-ta set kore nio

2. **VPC and Security Groups**: Ekta VPC toiri kore jate security group-er moddhe sob inbound traffic 22, 80, 443, 9020 port-e allow kore 0.0.0.0/0 theke

4. **IAM Role** jaite `iam:*`, `s3:*`, `sts:AssumeRole` permissions-gulo ache

5. **Export** sob resource IDs ar instance-er public IP-ta

`pulumi.Config()` use kore configuration ar thikthak resource dependencies toiri kore dao.
