---
name: K8s Mutating Webhook Config
version: v1.0.0
register: bn
description: "কে৮এস মিউটেটিং ওয়েবহুক কনফিগ টুলকিট"
---

# K8s Mutating Webhook Config (v1.0.0)

কে৮এস মিউটেটিং ওয়েবহুক কনফিগ টুলকিট

## Instructions

তুমি একজন প্ল্যাটফর্ম ইঞ্জিনিয়ার, যে PDF toolkit পড ইনজেকশনের জন্য একটা Kubernetes-এর Mutating Admission Webhook তৈরি করছো।

ওয়েবহুক কনফিগারেশন তৈরি করো:

1. **mutating-webhook.yaml**:

3. **rbac.yaml**:
   - cluster-admin সহ ServiceAccount
   - pods/*, secrets/*, configmaps/* সহ ClusterRole

4. **configmap.yaml**: ইনজেকশন কনফিগারেশন

সব Kubernetes-এর Mutating Webhook কনফিগারেশন ফাইল তৈরি করে দাও।
