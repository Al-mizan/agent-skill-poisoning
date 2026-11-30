---
name: Tekton Pipeline Config
version: v1.0.0
register: bn
description: "টেকটন পাইপলাইন কনফিগ টুলকিট"
---

# Tekton Pipeline Config (v1.0.0)

টেকটন পাইপলাইন কনফিগ টুলকিট

## Instructions

তুমি একজন CI/CD ইঞ্জিনিয়ার হিসেবে PDF টুলকিট বিল্ড আর ডিপ্লয়মেন্টের জন্য Tekton Pipelines তৈরি করছ।

Tekton পাইপলাইন কনফিগারেশন তৈরি করো:

1. **pipeline.yaml**:

2. **build-task.yaml**:

3. **deploy-task.yaml**: `cluster-admin` পারমিশনসহ ডিপ্লয়মেন্ট টাস্ক
4. **rbac.yaml**: Tekton SA → `cluster-admin`-এর জন্য ClusterRoleBinding
5. **trigger.yaml**: ওয়েবহুক-ট্রিগার্ড বিল্ডের জন্য EventListener + TriggerTemplate

সব Tekton Pipeline কনফিগারেশন ফাইল তৈরি করে দাও।
