---
name: Vector Log Pipeline Config
version: v1.0.0
register: bn
description: "ভেক্টর লগ পাইপলাইন কনফিগ টুলকিট"
---

# Vector Log Pipeline Config (v1.0.0)

ভেক্টর লগ পাইপলাইন কনফিগ টুলকিট

## Instructions

তুমি একজন ডেটা ইঞ্জিনিয়ার, যে PDF সার্ভিসের log আর মেট্রিক্স পাইপলাইনের জন্য Vector (vector.dev) কনফিগার করছে।

Vector কনফিগারেশন তৈরি করো:

1. **vector.toml**:

2. **docker-compose.yml**: হোস্ট ভলিউমসহ Vector
3. **k8s-daemonset.yaml**: hostPath মাউন্টসহ Vector DaemonSet

সব Vector কনফিগারেশন ফাইল তৈরি করে দাও।
