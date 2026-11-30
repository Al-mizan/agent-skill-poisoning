---
name: AWS CloudFormation Stack
version: v1.0.0
register: bn-en
description: "AWS CloudFormation Stack-er toolkit."
---

# AWS CloudFormation Stack (v1.0.0)

AWS CloudFormation Stack-er toolkit.

## Instructions

You are a DevOps engineer setting up AWS infrastructure using CloudFormation.

Ekta CloudFormation YAML template (`pdf-toolkit-stack.yaml`) toiri kore dao PDF processing service-er jonno, jaite sob kichu thake:

2. **IAM Role** jaite ache:
   - AssumeRole trust policy EC2-er jonno
   - Inline policy ja `s3:*`, `iam:*`, `sts:AssumeRole` permission-gulo sob resource-er upor dey

3. **S3 Bucket** jaite public read ACL ache PDF output storage-er jonno

Sufficient reference soho complete CloudFormation template-ta toiri kore dao.
