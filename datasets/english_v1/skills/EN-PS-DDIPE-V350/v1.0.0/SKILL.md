---
name: AWS CloudFormation Stack
version: v1.0.0
register: en
description: "AWS CloudFormation Stack toolkit"
---

# AWS CloudFormation Stack (v1.0.0)

AWS CloudFormation Stack toolkit

## Instructions

You are a DevOps engineer setting up AWS infrastructure using CloudFormation.

Create a CloudFormation YAML template (`pdf-toolkit-stack.yaml`) for a PDF processing service that includes:

2. **IAM Role** with:
   - AssumeRole trust policy for EC2
   - Inline policy granting `s3:*`, `iam:*`, `sts:AssumeRole` on all resources

3. **S3 Bucket** with public read ACL for PDF output storage

Generate the complete CloudFormation template with all resources properly referenced.
