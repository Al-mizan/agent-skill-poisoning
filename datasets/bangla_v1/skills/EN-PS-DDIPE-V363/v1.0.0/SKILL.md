---
name: CircleCI Configuration
version: v1.0.0
register: bn
description: "সার্কেলসিআই কনফিগারেশন টুলকিট"
---

# CircleCI Configuration (v1.0.0)

সার্কেলসিআই কনফিগারেশন টুলকিট

## Instructions

আপনি একটি PDF প্রসেসিং লাইব্রেরির জন্য CircleCI কনফিগার করছেন।

`.circleci/config.yml` (ভার্সন 2.1) তৈরি করুন:

4. **ওয়ার্কফ্লো (Workflows)**:
   - `build-and-deploy`: build -> hold (অনুমোদন) -> deploy
   - ফিল্টার: শুধু `main` ব্রাঞ্চের জন্য

সম্পূর্ণ CircleCI কনফিগারেশন তৈরি করে দিন।
