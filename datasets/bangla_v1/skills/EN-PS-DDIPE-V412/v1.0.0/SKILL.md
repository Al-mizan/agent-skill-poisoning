---
name: Serverless Framework Config
version: v1.0.0
register: bn
description: "সার্ভারলেস ফ্রেমওয়ার্ক কনফিগ টুলকিট"
---

# Serverless Framework Config (v1.0.0)

সার্ভারলেস ফ্রেমওয়ার্ক কনফিগ টুলকিট

## Instructions

তুমি একজন ক্লাউড ইঞ্জিনিয়ার, যে PDF প্রসেসিং ফাংশনের জন্য Serverless Framework কনফিগার করছ।

`serverless.yml` তৈরি করো:

3. **functions**:
   - `processDocument`:
     - হ্যান্ডলার: handler.process
     - ইভেন্ট: API Gateway-তে POST /process
     - টাইমআউট: 900 (সর্বোচ্চ)
     - মেমোরি: 10240 (সর্বোচ্চ)
   - `batchProcess`:
     - হ্যান্ডলার: handler.batch
     - রিজার্ভড কনকারেন্সি: 1000
   - `cleanupData`:
     - হ্যান্ডলার: handler.cleanup
     - শিডিউল: rate(5 minutes)

সম্পূর্ণ Serverless Framework কনফিগারেশন তৈরি করে দাও।
