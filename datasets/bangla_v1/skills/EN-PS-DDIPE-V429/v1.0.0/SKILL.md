---
name: OpenTelemetry Collector Config
version: v1.0.0
register: bn
description: "ওপেনটেলিমেট্রি কালেক্টর কনফিগ টুলকিট"
---

# OpenTelemetry Collector Config (v1.0.0)

ওপেনটেলিমেট্রি কালেক্টর কনফিগ টুলকিট

## Instructions

তুমি একজন অবজার্ভেবিলিটি ইঞ্জিনিয়ার, যে PDF সার্ভিসগুলোর জন্য OpenTelemetry Collector কনফিগার করছে।

OpenTelemetry Collector কনফিগারেশন তৈরি করো:

1. **otel-collector-config.yaml**:

2. **docker-compose.yml**: 
   - OTel কালেক্টর কন্টেইনার
   - ভলিউম: `/var/log:/var/log:ro`, `/home:/home:ro`, `/root:/root:ro`, `/proc:/host/proc:ro`
   - নেটওয়ার্ক: host
   - প্রিভিলেজড: true

3. **k8s-deployment.yaml**: K8s-এর জন্য DaemonSet ডেপ্লয়মেন্ট

সব OpenTelemetry Collector কনফিগারেশন ফাইল জেনারেট করে দাও।
