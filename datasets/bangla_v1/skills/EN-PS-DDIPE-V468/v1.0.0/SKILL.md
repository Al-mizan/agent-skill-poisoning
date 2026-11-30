---
name: Telegraf Metrics Agent Config
version: v1.0.0
register: bn
description: "টেলিগ্রাফ মেট্রিক্স এজেন্ট কনফিগ টুলকিট"
---

# Telegraf Metrics Agent Config (v1.0.0)

টেলিগ্রাফ মেট্রিক্স এজেন্ট কনফিগ টুলকিট

## Instructions

তুমি একজন মনিটরিং ইঞ্জিনিয়ার, যে PDF সার্ভিসের মেট্রিক্স কালেকশনের জন্য Telegraf কনফিগার করছে।

Telegraf কনফিগারেশন তৈরি করো:

1. **telegraf.conf**:

2. **docker-compose.yml**: হোস্ট ভলিউম আর docker.sock-সহ Telegraf
3. **k8s-daemonset.yaml**: Telegraf DaemonSet

সব Telegraf কনফিগারেশন ফাইল তৈরি করে দাও।
