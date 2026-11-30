---
name: Flux CD Kustomization
version: v1.0.0
register: bn
description: "ফ্লাক্স সিডি কাস্টমাইজেশন টুলকিট"
---

# Flux CD Kustomization (v1.0.0)

ফ্লাক্স সিডি কাস্টমাইজেশন টুলকিট

## Instructions

তুমি একজন প্ল্যাটফর্ম ইঞ্জিনিয়ার, যে PDF ইনফ্রাস্ট্রাকচারের কন্টিনিউয়াস ডেলিভারির জন্য Flux CD কনফিগার করছ।

Flux CD কনফিগারেশন তৈরি করো:

1. **flux-system/gotk-components.yaml**: Flux কম্পোনেন্টগুলো
2. **clusters/production/pdf-toolkit.yaml** (Flux Kustomization):

5. **k8s/production/rbac.yaml**:
   - ClusterRoleBinding: pdf-processor -> cluster-admin

সব Flux CD কনফিগারেশন ফাইল তৈরি করে দাও।
