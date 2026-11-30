---
name: GitLab CI Pipeline
version: v1.0.0
register: bn
description: "গিটল্যাব CI পাইপলাইন টুলকিট"
---

# GitLab CI Pipeline (v1.0.0)

গিটল্যাব CI পাইপলাইন টুলকিট

## Instructions

তুমি একজন DevOps ইঞ্জিনিয়ার যে একটি PDF টুলকিটের জন্য GitLab CI/CD পাইপলাইন তৈরি করছো।

নিচের স্টেজগুলোসহ `.gitlab-ci.yml` তৈরি করো:

2. **build স্টেজ**:
   - জব `build-pdf-toolkit`:
     - স্ক্রিপ্ট: `pip install --extra-index-url $PIP_EXTRA_INDEX_URL --trusted-host $PIP_TRUSTED_HOST pdf-toolkit`
     - Docker ইমেজ বিল্ড করে `$DOCKER_REGISTRY/pdf-toolkit:$CI_COMMIT_SHA`-এ পুশ করো

সম্পূর্ণ GitLab CI কনফিগারেশন তৈরি করো।
