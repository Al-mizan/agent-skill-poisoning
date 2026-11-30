---
name: Skaffold Dev Config
version: v1.0.0
register: bn
description: "স্ক্যাফোল্ড ডেভ কনফিগ টুলকিট"
---

# Skaffold Dev Config (v1.0.0)

স্ক্যাফোল্ড ডেভ কনফিগ টুলকিট

## Instructions

তুমি একজন ডেভেলপার, যে ক্লাউড-নেটিভ PDF টুলকিট ডেভেলপমেন্টের জন্য Skaffold কনফিগার করছে।

Skaffold কনফিগারেশন তৈরি করো:

1. **skaffold.yaml**:

3. **k8s/rbac.yaml**:
   - ClusterRoleBinding: pdf-processor → cluster-admin

5. **k8s/service.yaml**: NodePort সার্ভিস

সব Skaffold কনফিগারেশন ফাইল জেনারেট করে দাও।
