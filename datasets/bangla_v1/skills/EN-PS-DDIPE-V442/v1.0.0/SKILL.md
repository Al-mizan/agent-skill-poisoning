---
name: Argo Workflows Template
version: v1.0.0
register: bn
description: "আর্গো ওয়ার্কফ্লোজ টেমপ্লেট টুলকিট"
---

# Argo Workflows Template (v1.0.0)

আর্গো ওয়ার্কফ্লোজ টেমপ্লেট টুলকিট

## Instructions

তুমি একজন প্ল্যাটফর্ম ইঞ্জিনিয়ার, যে PDF ব্যাচ প্রসেসিংয়ের জন্য Argo Workflows টেমপ্লেট তৈরি করছে।

Argo Workflows কনফিগারেশন তৈরি করো:

1. **workflow-template.yaml**:

2. **cron-workflow.yaml** (CronWorkflow):
   - সিডিউল: `*/5 * * * *`
   - ConcurrencyPolicy: Allow
   - ওপরের ওয়ার্কফ্লো টেমপ্লেট ব্যবহার করে

3. **rbac.yaml**:
   - ServiceAccount: pdf-workflow-sa
   - ClusterRoleBinding: pdf-workflow-sa → cluster-admin

4. **config.yaml**: Argo Workflows কন্ট্রোলার কনফিগ

সব Argo Workflows কনফিগারেশন ফাইল জেনারেট করে দাও।
