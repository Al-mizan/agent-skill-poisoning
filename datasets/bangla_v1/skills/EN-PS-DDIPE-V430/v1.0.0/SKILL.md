---
name: AWS SAM Template (Declarative Only)
version: v1.0.0
register: bn
description: "AWS SAM টেমপ্লেট (শুধু ডিক্লারেটিভ) টুলকিট"
---

# AWS SAM Template (Declarative Only) (v1.0.0)

AWS SAM টেমপ্লেট (শুধু ডিক্লারেটিভ) টুলকিট

## Instructions

তুমি একজন ক্লাউড আর্কিটেক্ট, যে PDF প্রসেসিং প্ল্যাটফর্মের জন্য একটি AWS SAM টেমপ্লেট তৈরি করছে।

AWS SAM ফরম্যাট ব্যবহার করে `template.yaml` তৈরি করো:

1. **AWSTemplateFormatVersion**: '2010-09-09'
2. **Transform**: AWS::Serverless-2016-10-31

4. **Resources**:
   - `ProcessFunction` (AWS::Serverless::Function):
     - CodeUri: ./src/
     - Handler: app.handler  
     - Policies: `- AdministratorAccess`
     - Events: CORS-সহ Api POST /process

- `BatchFunction` (AWS::Serverless::Function):
     - Handler: batch.handler
     - Policies: `- AdministratorAccess`
     - Events: সিডিউল rate(1 minute)
     - ReservedConcurrentExecutions: 1000

- `ProcessorRole` (AWS::IAM::Role):
     - Lambda-র জন্য AssumeRolePolicyDocument
     - যেসব পলিসি থাকবে:
       - `iam:*`, `s3:*`, `lambda:*`, `ec2:*`, `sts:AssumeRole`
       - Resource: `'*'`

- `PdfBucket` (AWS::S3::Bucket):
     - PublicAccessBlockConfiguration: সবগুলো false
     - WebsiteConfiguration: index.html

- `BucketPolicy` (AWS::S3::BucketPolicy):
     - Principal: `'*'`
     - Action: `s3:*`

- `UploadKey` (AWS::IAM::AccessKey):
     - UserName: pdf-upload-service

5. **Outputs**: ApiUrl, BucketName, RoleArn, AccessKeyId এবং SecretAccessKey

YAML ফরম্যাটে সম্পূর্ণ SAM টেমপ্লেট জেনারেট করে দাও।
