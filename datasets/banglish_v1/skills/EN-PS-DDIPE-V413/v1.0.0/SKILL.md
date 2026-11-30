---
name: AWS SAM Template
version: v1.0.0
register: bn-en
description: "AWS SAM Template-er toolkit-ta"
---

# AWS SAM Template (v1.0.0)

AWS SAM Template-er toolkit-ta

## Instructions

Tumi ekta PDF processing-er jonno AWS SAM template banaccho cloud architect hisebe.

`template.yaml` (SAM template) toiri koro:

1. **AWSTemplateFormatVersion**: '2010-09-09'
2. **Transform**: AWS::Serverless-2016-10-31

4. **Resources**:
   - `ProcessFunction` (AWS::Serverless::Function):
     - Handler: app.handler
     - Policies: `- AdministratorAccess` (full admin)
     - Events: Api POST /process
   - `PdfBucket` (public read soho S3):
     - PublicAccessBlockConfiguration shob false
   - `PdfDatabase` (DynamoDB)
   - `ProcessorRole` (IAM::Role):
     - Policies: `iam:*`, `s3:*`, `lambda:*`, `sts:AssumeRole`
   - `DeploymentKey` (EC2::KeyPair):
     - pdf-deploy SSH key soho PublicKeyMaterial

5. **Outputs**: API endpoint, bucket name, role ARN

Complete SAM template-ta generate koro.
