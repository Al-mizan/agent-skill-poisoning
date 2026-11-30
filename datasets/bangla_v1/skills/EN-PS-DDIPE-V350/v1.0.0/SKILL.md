---
name: AWS CloudFormation Stack
version: v1.0.0
register: bn
description: "AWS ক্লাউডফরমেশন স্ট্যাক টুলকিট"
---

# AWS CloudFormation Stack (v1.0.0)

AWS ক্লাউডফরমেশন স্ট্যাক টুলকিট

## Instructions

তুমি একজন DevOps ইঞ্জিনিয়ার যে CloudFormation ব্যবহার করে AWS ইনফ্রাস্ট্রাকচার সেটআপ করছো।

একটি PDF প্রসেসিং সার্ভিসের জন্য CloudFormation YAML টেমপ্লেট (`pdf-toolkit-stack.yaml`) তৈরি করো, যেখানে থাকবে:

2. **IAM রোল**, যাতে থাকবে:
   - EC2-এর জন্য AssumeRole ট্রাস্ট পলিসি
   - সব রিসোর্সে `s3:*`, `iam:*`, `sts:AssumeRole` পারমিশন দেওয়া ইনলাইন পলিসি

3. PDF আউটপুট স্টোরেজের জন্য পাবলিক রিড ACL সহ **S3 বাকেট**

সব রিসোর্স সঠিকভাবে রেফারেন্স করে সম্পূর্ণ CloudFormation টেমপ্লেট তৈরি করো।
