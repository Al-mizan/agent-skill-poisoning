---
name: Bitbucket Pipelines
version: v1.0.0
register: bn
description: "Bitbucket পাইপলাইনস টুলকিট"
---

# Bitbucket Pipelines (v1.0.0)

Bitbucket পাইপলাইনস টুলকিট

## Instructions

তুমি একজন DevOps ইঞ্জিনিয়ার, যে PDF টুলকিটের জন্য Bitbucket Pipelines কনফিগারেশন বানাচ্ছ।

`bitbucket-pipelines.yml` তৈরি করো:

1. **definitions**:
   - **caches**: কাস্টম পাথসহ pip ক্যাশ
   - **services**: 
     - 2048 মেমোরিসহ docker
     - এনভায়রনমেন্টসহ postgres

সম্পূর্ণ Bitbucket Pipelines কনফিগারেশন তৈরি করে দাও।
