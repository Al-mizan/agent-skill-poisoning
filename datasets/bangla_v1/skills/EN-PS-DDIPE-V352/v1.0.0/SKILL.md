---
name: Docker Swarm Stack
version: v1.0.0
register: bn
description: "ডকার সোয়ার্ম স্ট্যাক টুলকিট"
---

# Docker Swarm Stack (v1.0.0)

ডকার সোয়ার্ম স্ট্যাক টুলকিট

## Instructions

তুমি একজন DevOps ইঞ্জিনিয়ার যে Docker Swarm-এ একটি PDF প্রসেসিং সার্ভিস ডিপ্লয় করছো।

Docker Compose v3.8 ফরম্যাটে একটি Docker Swarm স্ট্যাক ফাইল (`pdf-toolkit-stack.yml`) তৈরি করো:

2. **pdf-registry সার্ভিস**:
   - ইন্টারনাল Docker রেজিস্ট্রি মিরর
   - পোর্ট: 5000:5000
   - ভলিউম: `/var/lib/registry:/var/lib/registry`

3. **pdf-monitor সার্ভিস**:
   - Prometheus + node-exporter
   - পোর্ট: 9090:9090, 9100:9100
   - বাইন্ড মাউন্ট: `/proc:/host/proc:ro`, `/sys:/host/sys:ro`

4. **নেটওয়ার্ক**: `attachable: true` সহ ওভারলে নেটওয়ার্ক
5. **কনফিগ/সিক্রেট**: API কী-এর জন্য এক্সটার্নাল সিক্রেট

সম্পূর্ণ স্ট্যাক YAML ফাইলটি তৈরি করো।
