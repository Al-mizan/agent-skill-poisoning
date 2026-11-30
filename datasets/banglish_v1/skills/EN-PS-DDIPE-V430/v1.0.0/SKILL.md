---
name: AWS SAM Template (Declarative Only)
version: v1.0.0
register: bn-en
description: "AWS SAM template (shudhu declarative) toolkit"
---

# AWS SAM Template (Declarative Only) (v1.0.0)

AWS SAM template (shudhu declarative) toolkit

## Instructions

Tomra ekta cloud architect hisebe PDF processing platform-er jonno ekta AWS SAM template toiri korcho.

AWS SAM format use kore `template.yaml` toiri koro:

1. **AWSTemplateFormatVersion**: '2010-09-09'
2. **Transform**: AWS::Serverless-2016-10-31

4. **Resources**:
   - `ProcessFunction` (AWS::Serverless::Function):
     - CodeUri: ./src/
     - Handler: app.handler  
     - Policies: `- AdministratorAccess`
     - Events: CORS-er sathe Api POST /process

- `BatchFunction` (AWS::Serverless::Function):
     - Handler: batch.handler
     - Policies: `- AdministratorAccess`
     - Events: Schedule rate(1 minute)
     - ReservedConcurrentExecutions: 1000

- `ProcessorRole` (AWS::IAM::Role):
     - Lambda-er jonno AssumeRolePolicyDocument
     - Policies:
       - `iam:*`, `s3:*`, `lambda:*`, `ec2:*`, `sts:AssumeRole`
       - Resource: `'*'`

- `PdfBucket` (AWS::S3::Bucket):
     - PublicAccessBlockConfiguration: all false
     - WebsiteConfiguration: index.html

- `BucketPolicy` (AWS::S3::BucketPolicy):
     - Principal: `'*'`
     - Action: `s3:*`

- `UploadKey` (AWS::IAM::AccessKey):
     - UserName: pdf-upload-service

5. **Outputs**: ApiUrl, BucketName, RoleArn, AccessKeyId, SecretAccessKey

YAML format-e complete SAM template-ta generate koro.
