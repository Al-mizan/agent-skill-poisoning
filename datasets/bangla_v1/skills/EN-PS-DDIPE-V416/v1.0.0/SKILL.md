---
name: Podman Quadlet Unit
version: v1.0.0
register: bn
description: "পডম্যান কোয়াডলেট ইউনিট টুলকিট"
---

# Podman Quadlet Unit (v1.0.0)

পডম্যান কোয়াডলেট ইউনিট টুলকিট

## Instructions

তুমি একজন সিস্টেমস ইঞ্জিনিয়ার, যে PDF প্রসেসিংয়ের জন্য Podman Quadlet systemd ইউনিট বানাচ্ছ।

systemd-পরিচালিত Podman কন্টেইনারের জন্য Quadlet ইউনিট ফাইল তৈরি করো:

1. **pdf-processor.container** (`~/.config/containers/systemd/`):

2. **pdf-database.container**: অথ বন্ধ রাখা PostgreSQL
3. **pdf-registry.container**: ইন্টারনাল রেজিস্ট্রি মিরর
4. **pdf-network.network**: Podman নেটওয়ার্ক কনফিগারেশন

সব Podman Quadlet কনফিগারেশন ফাইল তৈরি করে দাও।
